import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.preprocessing import MinMaxScaler
from app.models.trading_models import TradingDecision, MarketState

class AIService:
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.sequence_length = 60
        
    def create_lstm_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """Create LSTM model for price prediction"""
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            LSTM(50),
            Dropout(0.2),
            Dense(25),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mean_squared_error')
        return model
    
    async def prepare_data(self, data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM training"""
        feature_columns = ['close', 'volume', 'rsi', 'macd', 'bb_upper', 'bb_lower']
        features = data[feature_columns].values
        
        # Scale features
        scaler = MinMaxScaler()
        scaled_features = scaler.fit_transform(features)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_features)):
            X.append(scaled_features[i-self.sequence_length:i])
            y.append(scaled_features[i, 0])  # Predict close price
            
        return np.array(X), np.array(y)
    
    async def train_model(self, symbol: str, data: pd.DataFrame) -> bool:
        """Train AI model for specific symbol"""
        try:
            X, y = await self.prepare_data(data)
            
            if len(X) == 0:
                return False
            
            # Create and train model
            model = self.create_lstm_model((X.shape[1], X.shape[2]))
            
            history = model.fit(
                X, y, 
                epochs=50, 
                batch_size=32, 
                validation_split=0.2,
                verbose=0
            )
            
            self.models[symbol] = model
            return True
            
        except Exception as e:
            print(f"Error training model for {symbol}: {e}")
            return False
    
    async def predict(self, symbol: str, market_state: MarketState) -> TradingDecision:
        """Generate trading decision based on AI prediction"""
        try:
            if symbol not in self.models:
                return TradingDecision(
                    symbol=symbol,
                    action="HOLD",
                    confidence=0.0,
                    reason="Model not trained"
                )
            
            # Prepare current market state for prediction
            # This would use real-time data to make prediction
            
            # Placeholder prediction logic
            prediction = 0.5  # Neutral prediction
            confidence = 0.6
            
            if prediction > 0.7:
                action = "BUY"
            elif prediction < 0.3:
                action = "SELL"
            else:
                action = "HOLD"
            
            return TradingDecision(
                symbol=symbol,
                action=action,
                confidence=confidence,
                reason="AI model prediction"
            )
            
        except Exception as e:
            return TradingDecision(
                symbol=symbol,
                action="HOLD",
                confidence=0.0,
                reason=f"Prediction error: {e}"
            )