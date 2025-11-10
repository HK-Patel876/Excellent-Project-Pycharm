import pandas as pd
import numpy as np
from typing import List, Dict
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from app.utils.indicators import TechnicalIndicators

class FeatureEngineer:
    """Advanced feature engineering for trading models"""
    
    def __init__(self):
        self.technical_indicators = TechnicalIndicators()
        self.scalers = {}
    
    def create_advanced_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create advanced features for AI models"""
        if data.empty:
            return data
        
        df = data.copy()
        
        # Price-based features
        df = self._create_price_features(df)
        
        # Volume-based features
        df = self._create_volume_features(df)
        
        # Volatility features
        df = self._create_volatility_features(df)
        
        # Momentum features
        df = self._create_momentum_features(df)
        
        # Mean reversion features
        df = self._create_mean_reversion_features(df)
        
        # Cycle features
        df = self._create_cycle_features(df)
        
        return df
    
    def _create_price_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create price-based features"""
        # Price changes at different horizons
        for period in [1, 5, 10, 20]:
            df[f'price_change_{period}'] = df['close'].pct_change(period)
            df[f'high_low_ratio_{period}'] = (df['high'] - df['low']) / df['close']
        
        # Price position relative to recent range
        df['price_position_20'] = (df['close'] - df['low'].rolling(20).min()) / \
                                 (df['high'].rolling(20).max() - df['low'].rolling(20).min())
        
        # Gap features
        df['overnight_gap'] = (df['open'] - df['close'].shift(1)) / df['close'].shift(1)
        df['intraday_move'] = (df['close'] - df['open']) / df['open']
        
        return df
    
    def _create_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create volume-based features"""
        if 'volume' not in df.columns:
            return df
        
        # Volume trends
        df['volume_sma_5'] = df['volume'].rolling(5).mean()
        df['volume_sma_20'] = df['volume'].rolling(20).mean()
        df['volume_ratio_5_20'] = df['volume_sma_5'] / df['volume_sma_20']
        
        # Volume-price relationship
        df['volume_price_correlation_10'] = df['volume'].rolling(10).corr(df['close'])
        df['obv'] = self._calculate_obv(df)
        
        # Volume spikes
        df['volume_zscore'] = (df['volume'] - df['volume'].rolling(20).mean()) / \
                             df['volume'].rolling(20).std()
        df['volume_spike'] = (df['volume_zscore'] > 2).astype(int)
        
        return df
    
    def _create_volatility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create volatility-based features"""
        returns = df['close'].pct_change()
        
        # Historical volatility
        for period in [5, 10, 20]:
            df[f'volatility_{period}'] = returns.rolling(period).std()
        
        # Parkinson volatility (using high-low range)
        df['parkinson_vol'] = np.sqrt(1/(4*np.log(2)) * 
                                   ((np.log(df['high']/df['low']))**2).rolling(20).mean())
        
        # Volatility ratio (short-term vs long-term)
        df['volatility_ratio'] = df['volatility_5'] / df['volatility_20']
        
        # Volatility regime
        df['high_vol_regime'] = (df['volatility_20'] > df['volatility_20'].quantile(0.7)).astype(int)
        
        return df
    
    def _create_momentum_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create momentum-based features"""
        # Rate of Change
        for period in [5, 10, 20]:
            df[f'roc_{period}'] = (df['close'] / df['close'].shift(period) - 1) * 100
        
        # Williams %R
        df['williams_r'] = (df['high'].rolling(14).max() - df['close']) / \
                          (df['high'].rolling(14).max() - df['low'].rolling(14).min()) * -100
        
        # Commodity Channel Index
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        sma_typical = typical_price.rolling(20).mean()
        mad_typical = typical_price.rolling(20).apply(lambda x: np.mean(np.abs(x - np.mean(x))))
        df['cci'] = (typical_price - sma_typical) / (0.015 * mad_typical)
        
        return df
    
    def _create_mean_reversion_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create mean reversion features"""
        # Z-score of price relative to moving average
        for period in [20, 50]:
            sma = df['close'].rolling(period).mean()
            std = df['close'].rolling(period).std()
            df[f'zscore_{period}'] = (df['close'] - sma) / std
        
        # Bollinger Band position
        if 'bb_upper' in df.columns and 'bb_lower' in df.columns:
            df['bb_position'] = (df['close'] - df['bb_lower']) / (df['bb_upper'] - df['bb_lower'])
            df['bb_squeeze'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
        
        return df
    
    def _create_cycle_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create cyclical features"""
        # Day of week, month, etc.
        if 'timestamp' in df.columns:
            df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
            df['day_of_month'] = pd.to_datetime(df['timestamp']).dt.day
            df['week_of_year'] = pd.to_datetime(df['timestamp']).dt.isocalendar().week
            df['month'] = pd.to_datetime(df['timestamp']).dt.month
        
        # Fourier transforms for cycle detection
        prices = df['close'].values
        if len(prices) >= 50:
            try:
                fft = np.fft.fft(prices[-50:])
                frequencies = np.fft.fftfreq(50)
                dominant_freq = frequencies[np.argmax(np.abs(fft[1:])) + 1]
                df['dominant_cycle'] = 1 / dominant_freq if dominant_freq != 0 else 0
            except:
                df['dominant_cycle'] = 0
        
        return df
    
    def _calculate_obv(self, df: pd.DataFrame) -> pd.Series:
        """Calculate On-Balance Volume"""
        obv = [0]
        for i in range(1, len(df)):
            if df['close'].iloc[i] > df['close'].iloc[i-1]:
                obv.append(obv[-1] + df['volume'].iloc[i])
            elif df['close'].iloc[i] < df['close'].iloc[i-1]:
                obv.append(obv[-1] - df['volume'].iloc[i])
            else:
                obv.append(obv[-1])
        return pd.Series(obv, index=df.index)
    
    def normalize_features(self, df: pd.DataFrame, feature_columns: List[str]) -> pd.DataFrame:
        """Normalize features for AI models"""
        df_normalized = df.copy()
        
        for column in feature_columns:
            if column in df.columns:
                if column not in self.scalers:
                    self.scalers[column] = StandardScaler()
                
                # Handle NaN values
                valid_data = df[column].dropna().values.reshape(-1, 1)
                if len(valid_data) > 0:
                    self.scalers[column].fit(valid_data)
                    df_normalized[column] = self.scalers[column].transform(
                        df[column].values.reshape(-1, 1)
                    ).flatten()
        
        return df_normalized