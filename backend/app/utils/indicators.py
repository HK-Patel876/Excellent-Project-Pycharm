import pandas as pd
import numpy as np
import talib
from typing import Dict, Any

class TechnicalIndicators:
    """Technical indicator calculations"""
    
    @staticmethod
    def calculate_rsi(data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        return talib.RSI(data['close'], timeperiod=period)
    
    @staticmethod
    def calculate_macd(data: pd.DataFrame) -> Dict[str, pd.Series]:
        """Calculate MACD indicator"""
        macd, macd_signal, macd_hist = talib.MACD(data['close'])
        return {
            'macd': macd,
            'macd_signal': macd_signal,
            'macd_hist': macd_hist
        }
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.DataFrame, period: int = 20) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands"""
        upper, middle, lower = talib.BBANDS(
            data['close'], 
            timeperiod=period, 
            nbdevup=2, 
            nbdevdn=2
        )
        return {
            'bb_upper': upper,
            'bb_middle': middle,
            'bb_lower': lower
        }
    
    @staticmethod
    def calculate_sma(data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return talib.SMA(data['close'], timeperiod=period)
    
    @staticmethod
    def calculate_ema(data: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return talib.EMA(data['close'], timeperiod=period)
    
    def calculate_all(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        df = data.copy()
        
        # RSI
        df['rsi'] = self.calculate_rsi(df)
        
        # MACD
        macd_data = self.calculate_macd(df)
        df['macd'] = macd_data['macd']
        df['macd_signal'] = macd_data['macd_signal']
        df['macd_hist'] = macd_data['macd_hist']
        
        # Bollinger Bands
        bb_data = self.calculate_bollinger_bands(df)
        df['bb_upper'] = bb_data['bb_upper']
        df['bb_middle'] = bb_data['bb_middle']
        df['bb_lower'] = bb_data['bb_lower']
        df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        
        # Moving Averages
        df['sma_20'] = self.calculate_sma(df, 20)
        df['sma_50'] = self.calculate_sma(df, 50)
        df['ema_12'] = self.calculate_ema(df, 12)
        df['ema_26'] = self.calculate_ema(df, 26)
        
        # Volume indicators
        df['volume_sma'] = self.calculate_sma(df, 20)
        
        # Price changes
        df['price_change'] = df['close'].pct_change()
        df['volatility'] = df['price_change'].rolling(window=20).std()
        
        return df