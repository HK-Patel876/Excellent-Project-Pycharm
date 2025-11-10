import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, Optional

class LSTMModel:
    def __init__(self, sequence_length: int = 60, features: list = None):
        self.sequence_length = sequence_length
        self.features = features or ['close', 'volume', 'rsi', 'macd', 'bb_width', 'volatility']
        self.model = None
        self.scaler = MinMaxScaler()
        
    def create_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """Create LSTM model architecture"""
        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            Dense(25),
            Dense(1)
        ])
        
        model.compile(optimizer='adam', loss='mean_squared_error')
        return model
    
    def prepare_data(self, data: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training"""
        # Select features and target
        feature_data = data[self.features].values
        target_data = data['close'].values.reshape(-1, 1)
        
        # Scale the data
        scaled_features = self.scaler.fit_transform(feature_data)
        scaled_target = self.scaler.fit_transform(target_data)
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_features)):
            X.append(scaled_features[i-self.sequence_length:i])
            y.append(scaled_target[i, 0])
            
        return np.array(X), np.array(y)
    
    def train(self, data: pd.DataFrame, epochs: int = 100, validation_split: float = 0.2) -> dict:
        """Train the LSTM model"""
        # Prepare data
        X, y = self.prepare_data(data)
        
        if len(X) == 0:
            return {'error': 'Insufficient data for training'}
        
        # Create model
        self.model = self.create_model((X.shape[1], X.shape[2]))
        
        # Train model
        history = self.model.fit(
            X, y,
            epochs=epochs,
            batch_size=32,
            validation_split=validation_split,
            verbose=1
        )
        
        return history.history
    
    def predict(self, data: pd.DataFrame) -> np.ndarray:
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained")
            
        X, _ = self.prepare_data(data)
        predictions = self.model.predict(X)
        
        # Inverse transform predictions
        predictions = self.scaler.inverse_transform(predictions.reshape(-1, 1))
        return predictions.flatten()
    
    def save_model(self, filepath: str):
        """Save the trained model"""
        if self.model is not None:
            self.model.save(filepath)
    
    def load_model(self, filepath: str):
        """Load a trained model"""
        self.model = tf.keras.models.load_model(filepath)