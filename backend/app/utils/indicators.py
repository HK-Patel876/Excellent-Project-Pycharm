import pandas as pd
import numpy as np
from typing import Optional
try:
    import talib
    HAS_TALIB = True
except ImportError:
    HAS_TALIB = False
    # Fallback to ta library
    try:
        import ta
        HAS_TA = True
    except ImportError:
        HAS_TA = False

class TechnicalIndicators:
    """
    Technical Indicators class that uses TA-Lib if available, otherwise falls back to ta library
    """
    
    def __init__(self):
        if not HAS_TALIB and not HAS_TA:
            print("Warning: No technical analysis library found. Using basic implementations.")
    
    def sma(self, data: pd.Series, period: int) -> pd.Series:
        """Simple Moving Average"""
        if HAS_TALIB:
            arr = np.asarray(data.values, dtype='float64')
            return pd.Series(talib.SMA(arr, timeperiod=period), index=data.index)
        else:
            return data.rolling(window=period).mean()
    
    def ema(self, data: pd.Series, period: int) -> pd.Series:
        """Exponential Moving Average"""
        if HAS_TALIB:
            return pd.Series(talib.EMA(data.values, timeperiod=period), index=data.index)
        else:
            return data.ewm(span=period).mean()
    
    def rsi(self, data: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        if HAS_TALIB:
            arr = np.asarray(data.values, dtype='float64')
            return pd.Series(talib.RSI(arr, timeperiod=period), index=data.index)
        elif HAS_TA:
            from ta.momentum import RSIIndicator
            return RSIIndicator(close=data, window=period).rsi()
        else:
            # Basic RSI implementation
            delta = data.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            return 100 - (100 / (1 + rs))
    
    def macd(self, data: pd.Series, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9):
        """MACD Indicator"""
        if HAS_TALIB:
            arr = np.asarray(data.values, dtype='float64')
            macd, macd_signal, macd_hist = talib.MACD(arr, 
                                                     fastperiod=fast_period, 
                                                     slowperiod=slow_period, 
                                                     signalperiod=signal_period)
            return (pd.Series(macd, index=data.index),
                    pd.Series(macd_signal, index=data.index),
                    pd.Series(macd_hist, index=data.index))
        elif HAS_TA:
            from ta.trend import MACD
            macd = MACD(close=data, window_slow=slow_period, window_fast=fast_period, window_sign=signal_period)
            return macd.macd(), macd.macd_signal(), macd.macd_diff()
        else:
            # Basic MACD implementation
            ema_fast = data.ewm(span=fast_period).mean()
            ema_slow = data.ewm(span=slow_period).mean()
            macd_line = ema_fast - ema_slow
            signal_line = macd_line.ewm(span=signal_period).mean()
            histogram = macd_line - signal_line
            return macd_line, signal_line, histogram
    
    def bollinger_bands(self, data: pd.Series, period: int = 20, std_dev: int = 2):
        """Bollinger Bands"""
        if HAS_TALIB:
            arr = np.asarray(data.values, dtype='float64')
            upper, middle, lower = talib.BBANDS(arr, 
                                               timeperiod=period, 
                                               nbdevup=std_dev, 
                                               nbdevdn=std_dev)
            return (pd.Series(upper, index=data.index),
                    pd.Series(middle, index=data.index),
                    pd.Series(lower, index=data.index))
        elif HAS_TA:
            from ta.volatility import BollingerBands
            bb = BollingerBands(close=data, window=period, window_dev=std_dev)
            return bb.bollinger_hband(), bb.bollinger_mavg(), bb.bollinger_lband()
        else:
            # Basic Bollinger Bands implementation
            sma = data.rolling(window=period).mean()
            std = data.rolling(window=period).std()
            upper_band = sma + (std * std_dev)
            lower_band = sma - (std * std_dev)
            return upper_band, sma, lower_band

    def calculate_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate a set of common technical indicators and attach them to the DataFrame."""
        if df is None or df.empty:
            return df

        df = df.copy()
        if 'close' not in df.columns:
            return df

        # RSI
        try:
            df['rsi'] = self.rsi(df['close'])
        except Exception:
            df['rsi'] = 50

        # MACD
        try:
            macd_line, signal_line, hist = self.macd(df['close'])
            df['macd'] = macd_line
            df['macd_signal'] = signal_line
            df['macd_hist'] = hist
        except Exception:
            df['macd'] = 0
            df['macd_signal'] = 0
            df['macd_hist'] = 0

        # SMA 20
        df['sma_20'] = self.sma(df['close'], 20)

        # Bollinger Bands
        try:
            upper, middle, lower = self.bollinger_bands(df['close'])
            df['bb_upper'] = upper
            df['bb_middle'] = middle
            df['bb_lower'] = lower
        except Exception:
            df['bb_upper'] = df['close']

        return df
