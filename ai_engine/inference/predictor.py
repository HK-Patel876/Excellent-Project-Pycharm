import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from datetime import datetime
from ai_engine.models.lstm_model import LSTMModel
from ai_engine.models.transformer_model import TransformerModel
from ai_engine.models.reinforcement_learning import RLAgent
from app.utils.logging import ai_logger

class Predictor:
    def __init__(self):
        self.models = {
            'lstm': LSTMModel(),
            'transformer': TransformerModel(),
            'rl': RLAgent()
        }
        self.model_weights = {
            'lstm': 0.4,
            'transformer': 0.4,
            'rl': 0.2
        }
    
    async def load_models(self):
        """Load all trained models"""
        try:
            for model_name, model in self.models.items():
                model_path = f"ai_engine/models/saved_models/{model_name}_model.h5"
                model.load_model(model_path)
                ai_logger.info(f"Loaded {model_name} model")
        except Exception as e:
            ai_logger.error(f"Error loading models: {e}")
    
    async def predict(self, symbol: str, data: pd.DataFrame) -> Dict:
        """Generate prediction for a symbol"""
        try:
            predictions = {}
            
            # LSTM prediction
            if isinstance(self.models['lstm'], LSTMModel):
                lstm_pred = await self._predict_lstm(symbol, data)
                predictions['lstm'] = lstm_pred
            
            # Transformer prediction
            if isinstance(self.models['transformer'], TransformerModel):
                transformer_pred = await self._predict_transformer(symbol, data)
                predictions['transformer'] = transformer_pred
            
            # RL prediction
            if isinstance(self.models['rl'], RLAgent):
                rl_pred = await self._predict_rl(symbol, data)
                predictions['rl'] = rl_pred
            
            # Ensemble predictions
            final_prediction = self._ensemble_predictions(predictions)
            
            return {
                'symbol': symbol,
                'timestamp': datetime.utcnow(),
                'prediction': final_prediction,
                'model_predictions': predictions,
                'confidence': final_prediction.get('confidence', 0)
            }
            
        except Exception as e:
            ai_logger.error(f"Error generating prediction for {symbol}: {e}")
            return {
                'symbol': symbol,
                'timestamp': datetime.utcnow(),
                'prediction': {'action': 'HOLD', 'confidence': 0},
                'error': str(e)
            }
    
    async def _predict_lstm(self, symbol: str, data: pd.DataFrame) -> Dict:
        """Generate LSTM prediction"""
        try:
            from data_pipeline.processors.data_processor import DataProcessor
            processor = DataProcessor()
            
            # Prepare data for LSTM
            X = processor.prepare_for_ai(data, sequence_length=60)
            
            if len(X) == 0:
                return {'action': 'HOLD', 'confidence': 0}
            
            # Make prediction
            classes, confidence = self.models['lstm'].predict(X[-1:])  # Use latest sequence
            
            action_map = {0: 'BUY', 1: 'SELL', 2: 'HOLD'}
            action = action_map.get(classes[0], 'HOLD')
            
            return {
                'action': action,
                'confidence': float(confidence[0]),
                'model_type': 'lstm'
            }
            
        except Exception as e:
            ai_logger.error(f"LSTM prediction error for {symbol}: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'error': str(e)}
    
    async def _predict_transformer(self, symbol: str, data: pd.DataFrame) -> Dict:
        """Generate Transformer prediction"""
        try:
            from data_pipeline.processors.data_processor import DataProcessor
            processor = DataProcessor()
            
            # Prepare data for Transformer
            X = processor.prepare_for_ai(data, sequence_length=60)
            
            if len(X) == 0:
                return {'action': 'HOLD', 'confidence': 0}
            
            # Make prediction
            classes, confidence = self.models['transformer'].predict(X[-1:])
            
            action_map = {0: 'BUY', 1: 'SELL', 2: 'HOLD'}
            action = action_map.get(classes[0], 'HOLD')
            
            return {
                'action': action,
                'confidence': float(confidence[0]),
                'model_type': 'transformer'
            }
            
        except Exception as e:
            ai_logger.error(f"Transformer prediction error for {symbol}: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'error': str(e)}
    
    async def _predict_rl(self, symbol: str, data: pd.DataFrame) -> Dict:
        """Generate RL prediction"""
        try:
            # Prepare state for RL agent
            state = self.models['rl'].prepare_state(data, len(data)-1)
            
            if state is None:
                return {'action': 'HOLD', 'confidence': 0}
            
            # Get action from RL agent
            action_idx = self.models['rl'].act(state)
            action_map = {0: 'HOLD', 1: 'BUY', 2: 'SELL'}
            action = action_map.get(action_idx, 'HOLD')
            
            # Get Q-values for confidence estimation
            q_values = self.models['rl'].model.predict(state.reshape(1, -1), verbose=0)[0]
            confidence = float(np.max(q_values) / np.sum(np.abs(q_values)) if np.sum(np.abs(q_values)) > 0 else 0.5)
            
            return {
                'action': action,
                'confidence': confidence,
                'model_type': 'rl'
            }
            
        except Exception as e:
            ai_logger.error(f"RL prediction error for {symbol}: {e}")
            return {'action': 'HOLD', 'confidence': 0, 'error': str(e)}
    
    def _ensemble_predictions(self, predictions: Dict) -> Dict:
        """Combine predictions from multiple models"""
        if not predictions:
            return {'action': 'HOLD', 'confidence': 0}
        
        # Calculate weighted votes
        buy_confidence = 0
        sell_confidence = 0
        hold_confidence = 0
        
        for model_name, prediction in predictions.items():
            weight = self.model_weights.get(model_name, 0.1)
            action = prediction.get('action', 'HOLD')
            confidence = prediction.get('confidence', 0)
            
            if action == 'BUY':
                buy_confidence += confidence * weight
            elif action == 'SELL':
                sell_confidence += confidence * weight
            else:  # HOLD
                hold_confidence += confidence * weight
        
        # Determine final action
        if buy_confidence > sell_confidence and buy_confidence > hold_confidence:
            final_action = 'BUY'
            final_confidence = buy_confidence
        elif sell_confidence > buy_confidence and sell_confidence > hold_confidence:
            final_action = 'SELL'
            final_confidence = sell_confidence
        else:
            final_action = 'HOLD'
            final_confidence = hold_confidence
        
        return {
            'action': final_action,
            'confidence': final_confidence,
            'model_contributions': {
                model: pred for model, pred in predictions.items()
            }
        }