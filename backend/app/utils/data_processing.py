import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import datetime, timedelta

class DataProcessor:
    @staticmethod
    def clean_market_data(df: pd.DataFrame) -> pd.DataFrame:
        """Clean and validate market data"""
        if df.empty:
            return df
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['timestamp'], keep='last')
        
        # Ensure timestamp is datetime
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Handle missing values
        df = df.ffill()  # Forward fill missing values
        
        # Remove outliers (prices that are 3 standard deviations from mean)
        for col in ['open', 'high', 'low', 'close']:
            if col in df.columns:
                mean = df[col].mean()
                std = df[col].std()
                df = df[(df[col] > mean - 3*std) & (df[col] < mean + 3*std)]
        
        return df
    
    @staticmethod
    def resample_data(df: pd.DataFrame, timeframe: str) -> pd.DataFrame:
        """Resample data to different timeframe"""
        if df.empty or 'timestamp' not in df.columns:
            return df
        
        df = df.set_index('timestamp')
        
        # Define resampling rules
        ohlc_dict = {
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }
        
        # Add any additional columns
        for col in df.columns:
            if col not in ohlc_dict:
                ohlc_dict[col] = 'last'
        
        # Resample
        resampled = df.resample(timeframe).agg(ohlc_dict)
        resampled = resampled.dropna().reset_index()
        
        return resampled
    
    @staticmethod
    def calculate_returns(df: pd.DataFrame) -> pd.DataFrame:
        """Calculate price returns and log returns"""
        df = df.copy()
        
        if 'close' in df.columns:
            df['price_return'] = df['close'].pct_change()
            df['log_return'] = np.log(df['close'] / df['close'].shift(1))
            
            # Calculate rolling returns
            df['return_5d'] = df['close'].pct_change(5)
            df['return_20d'] = df['close'].pct_change(20)
        
        return df
    
    @staticmethod
    def detect_anomalies(df: pd.DataFrame) -> pd.DataFrame:
        """Detect anomalous data points"""
        df = df.copy()
        
        if 'close' in df.columns:
            # Calculate rolling statistics
            rolling_mean = df['close'].rolling(window=20).mean()
            rolling_std = df['close'].rolling(window=20).std()
            
            # Identify anomalies (3 sigma)
            df['anomaly'] = np.where(
                abs(df['close'] - rolling_mean) > (3 * rolling_std), 1, 0
            )
        
        return df
    
    @staticmethod
    def create_lagged_features(df: pd.DataFrame, lags: List[int] = None) -> pd.DataFrame:
        """Create lagged features for time series analysis"""
        if lags is None:
            lags = [1, 2, 3, 5, 10]
        
        df = df.copy()
        
        if 'close' in df.columns:
            for lag in lags:
                df[f'close_lag_{lag}'] = df['close'].shift(lag)
                df[f'volume_lag_{lag}'] = df['volume'].shift(lag) if 'volume' in df.columns else None
        
        return df