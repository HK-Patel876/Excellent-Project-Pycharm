"""Basic data processor with minimal implementations used by the pipeline.

This file provides small, dependency-light implementations so the project
can be imported and run for basic integration and tests without the full
feature set.
"""
import pandas as pd
import numpy as np
from typing import Any


class DataProcessor:
	def process_real_time(self, data: Any) -> pd.DataFrame:
		"""Convert incoming real-time data into a DataFrame row."""
		try:
			df = pd.DataFrame([data])
			return df
		except Exception:
			return pd.DataFrame()

	def process_crypto_ticker(self, ticker: dict) -> pd.DataFrame:
		try:
			return pd.DataFrame([{
				'datetime': pd.Timestamp.now(),
				'open': ticker.get('last', 0),
				'high': ticker.get('last', 0),
				'low': ticker.get('last', 0),
				'close': ticker.get('last', 0),
				'volume': ticker.get('baseVolume', 0)
			}])
		except Exception:
			return pd.DataFrame()

	def clean_and_validate_data(self, df: pd.DataFrame) -> pd.DataFrame:
		if df is None or df.empty:
			return pd.DataFrame()
		# Ensure required columns exist
		for c in ['datetime', 'open', 'high', 'low', 'close', 'volume']:
			if c not in df.columns:
				df[c] = np.nan
		return df

	def calculate_features(self, df: pd.DataFrame) -> pd.DataFrame:
		# Minimal features: compute a few simple indicators expected by tests
		if df is None or df.empty:
			return pd.DataFrame()
		df = df.copy()

		# Price change (absolute and percent)
		df['price_change'] = df['close'].diff().fillna(0)
		df['price_change_pct'] = df['close'].pct_change().fillna(0)

		# Volatility (rolling std of returns)
		df['volatility_20'] = df['price_change_pct'].rolling(window=20, min_periods=1).std().fillna(0)

		# Volume ratio: current volume vs 20-period average
		df['volume_ratio'] = df['volume'] / df['volume'].rolling(window=20, min_periods=1).mean()
		df['volume_ratio'] = df['volume_ratio'].replace([np.inf, -np.inf], 0).fillna(0)

		# Provide basic RSI/MACD placeholders if not calculated elsewhere
		if 'rsi' not in df.columns:
			df['rsi'] = 50
		if 'macd' not in df.columns:
			df['macd'] = 0
		if 'bb_width' not in df.columns:
			df['bb_width'] = 0
		return df

	def prepare_for_ai(self, df: pd.DataFrame, sequence_length: int = 60):
		# Return small numpy array shaped (n, seq_len, features)
		if df is None or df.empty:
			return np.empty((0, sequence_length, 1))
		values = df['close'].fillna(0).astype(float).values
		if len(values) < sequence_length:
			return np.empty((0, sequence_length, 1))
		X = []
		for i in range(sequence_length, len(values)):
			X.append(values[i-sequence_length:i].reshape(sequence_length, 1))
		return np.array(X)

