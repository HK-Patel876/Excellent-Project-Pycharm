import asyncio
import time
import logging
from datetime import datetime
from ai_engine.models.lstm_model import LSTMModel
from ai_engine.models.transformer_model import TransformerModel
from ai_engine.models.reinforcement_learning import RLAgent
from ai_engine.inference.predictor import Predictor
from ai_engine.inference.strategy_executor import StrategyExecutor
from app.services.data_service import DataService
from app.db.database import get_db
from app.db.repos.data_repo import DataRepo
from app.utils.logging import ai_logger
from typing import Dict

class AIEngine:
    def __init__(self):
        self.data_service = DataService()
        self.predictor = Predictor()
        self.strategy_executor = StrategyExecutor()
        self.models = {}
        self.running = False
        
        # Initialize models
        self.lstm_model = LSTMModel()
        self.transformer_model = TransformerModel()
        self.rl_agent = RLAgent()
    
    async def start(self):
        """Start the AI engine"""
        self.running = True
        ai_logger.info("Starting AI Engine...")
        
        try:
            # Load trained models
            await self.load_models()
            
            # Start model training in background
            asyncio.create_task(self.continuous_training())
            
            # Start prediction service
            asyncio.create_task(self.run_predictions())
            
            # Start strategy execution
            asyncio.create_task(self.execute_strategies())
            
            ai_logger.info("AI Engine started successfully")
            
            # Keep the engine running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            ai_logger.error(f"Error in AI engine: {e}")
            self.running = False
    
    async def stop(self):
        """Stop the AI engine"""
        self.running = False
        ai_logger.info("Stopping AI Engine...")
    
    async def load_models(self):
        """Load pre-trained models"""
        try:
            # Load LSTM model
            await self.lstm_model.load_model("ai_engine/models/saved_models/lstm_model.h5")
            self.models['lstm'] = self.lstm_model
            ai_logger.info("LSTM model loaded successfully")
            
            # Load Transformer model
            await self.transformer_model.load_model("ai_engine/models/saved_models/transformer_model.h5")
            self.models['transformer'] = self.transformer_model
            ai_logger.info("Transformer model loaded successfully")
            
            # Load RL agent
            await self.rl_agent.load_model("ai_engine/models/saved_models/rl_agent.h5")
            self.models['rl'] = self.rl_agent
            ai_logger.info("RL agent loaded successfully")
            
        except Exception as e:
            ai_logger.warning(f"Could not load pre-trained models: {e}")
            ai_logger.info("Models will be trained from scratch")
    
    async def continuous_training(self):
        """Continuous model training with new data"""
        while self.running:
            try:
                ai_logger.info("Starting continuous training cycle...")
                
                # Get latest data
                db = next(get_db())
                data_repo = DataRepo(db)
                
                symbols = await data_repo.get_monitored_symbols()
                
                for symbol in symbols:
                    try:
                        # Get recent data for training
                        data = await data_repo.get_historical_data(symbol, "1D", limit=5000)
                        
                        if len(data) > 1000:  # Ensure enough data for training
                            # Train LSTM model
                            await self.lstm_model.train_on_new_data(symbol, data)
                            
                            # Train Transformer model
                            await self.transformer_model.train_on_new_data(symbol, data)
                            
                            # Update RL agent
                            await self.rl_agent.update_policy(symbol, data)
                            
                            ai_logger.info(f"Models updated for {symbol}")
                    
                    except Exception as e:
                        ai_logger.error(f"Error training models for {symbol}: {e}")
                
                # Wait 6 hours before next training cycle
                await asyncio.sleep(6 * 3600)
                
            except Exception as e:
                ai_logger.error(f"Error in continuous training: {e}")
                await asyncio.sleep(3600)  # Wait 1 hour before retry
    
    async def run_predictions(self):
        """Run predictions on market data"""
        while self.running:
            try:
                db = next(get_db())
                data_repo = DataRepo(db)
                
                symbols = await data_repo.get_monitored_symbols()
                
                for symbol in symbols:
                    try:
                        # Get recent data for prediction
                        data = await data_repo.get_historical_data(symbol, "1D", limit=100)
                        
                        if len(data) > 50:
                            # Generate predictions from all models
                            lstm_prediction = await self.lstm_model.predict(symbol, data)
                            transformer_prediction = await self.transformer_model.predict(symbol, data)
                            rl_prediction = await self.rl_agent.predict(symbol, data)
                            
                            # Ensemble predictions
                            final_prediction = self.ensemble_predictions(
                                lstm_prediction, transformer_prediction, rl_prediction
                            )
                            
                            # Store prediction
                            await data_repo.save_ai_prediction({
                                'symbol': symbol,
                                'timestamp': datetime.utcnow(),
                                'model_type': 'ensemble',
                                'prediction': final_prediction['prediction'],
                                'confidence': final_prediction['confidence'],
                                'features': final_prediction.get('features', {})
                            })
                            
                            # Cache prediction for real-time use
                            from data_pipeline.storage.redis_db import RedisDB
                            redis_db = RedisDB()
                            redis_db.set_signal(symbol, final_prediction['action'], final_prediction['confidence'])
                    
                    except Exception as e:
                        ai_logger.error(f"Error generating prediction for {symbol}: {e}")
                
                # Update predictions every 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                ai_logger.error(f"Error in prediction service: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def execute_strategies(self):
        """Execute trading strategies based on AI predictions"""
        while self.running:
            try:
                # Get signals from Redis
                from data_pipeline.storage.redis_db import RedisDB
                redis_db = RedisDB()
                
                symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'BTC/USDT']  # Example symbols
                
                for symbol in symbols:
                    try:
                        signal = redis_db.get_signal(symbol)
                        
                        if signal and signal['confidence'] > 0.7:  # High confidence threshold
                            # Execute strategy
                            await self.strategy_executor.execute_trade(
                                symbol=symbol,
                                action=signal['signal'],
                                confidence=signal['confidence']
                            )
                    
                    except Exception as e:
                        ai_logger.error(f"Error executing strategy for {symbol}: {e}")
                
                # Check for trading signals every 30 seconds
                await asyncio.sleep(30)
                
            except Exception as e:
                ai_logger.error(f"Error in strategy execution: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    def ensemble_predictions(self, lstm_pred: Dict, transformer_pred: Dict, rl_pred: Dict) -> Dict:
        """Combine predictions from multiple models"""
        # Weight models based on recent performance
        weights = {
            'lstm': 0.4,
            'transformer': 0.4,
            'rl': 0.2
        }
        
        # Calculate weighted prediction
        weighted_buy = (
            lstm_pred.get('buy_confidence', 0) * weights['lstm'] +
            transformer_pred.get('buy_confidence', 0) * weights['transformer'] +
            rl_pred.get('buy_confidence', 0) * weights['rl']
        )
        
        weighted_sell = (
            lstm_pred.get('sell_confidence', 0) * weights['lstm'] +
            transformer_pred.get('sell_confidence', 0) * weights['transformer'] +
            rl_pred.get('sell_confidence', 0) * weights['rl']
        )
        
        # Determine final action
        if weighted_buy > weighted_sell and weighted_buy > 0.5:
            action = 'BUY'
            confidence = weighted_buy
        elif weighted_sell > weighted_buy and weighted_sell > 0.5:
            action = 'SELL'
            confidence = weighted_sell
        else:
            action = 'HOLD'
            confidence = max(weighted_buy, weighted_sell)
        
        return {
            'action': action,
            'confidence': confidence,
            'model_contributions': {
                'lstm': lstm_pred,
                'transformer': transformer_pred,
                'rl': rl_pred
            }
        }

async def main():
    """Main function to run the AI engine"""
    engine = AIEngine()
    try:
        await engine.start()
    except KeyboardInterrupt:
        ai_logger.info("Received interrupt signal, shutting down...")
        await engine.stop()
    except Exception as e:
        ai_logger.error(f"Unexpected error: {e}")
        await engine.stop()

if __name__ == "__main__":
    asyncio.run(main())