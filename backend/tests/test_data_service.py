import pytest
import pandas as pd
from datetime import datetime
from app.services.data_service import DataService
from app.utils.indicators import TechnicalIndicators

class TestDataService:
    def setup_method(self):
        self.data_service = DataService()
        self.sample_data = pd.DataFrame({
            'timestamp': pd.date_range('2023-01-01', periods=100, freq='D'),
            'open': range(100, 200),
            'high': range(105, 205),
            'low': range(95, 195),
            'close': range(100, 200),
            'volume': range(1000, 1100)
        })
    
    def test_calculate_indicators(self):
        """Test technical indicator calculations"""
        indicators = TechnicalIndicators()
        data_with_indicators = indicators.calculate_all(self.sample_data)
        
        # Check that indicators are calculated
        assert 'rsi' in data_with_indicators.columns
        assert 'macd' in data_with_indicators.columns
        assert 'sma_20' in data_with_indicators.columns
        assert 'bb_upper' in data_with_indicators.columns
        
        # Check indicator values are reasonable
        assert data_with_indicators['rsi'].iloc[-1] <= 100
        assert data_with_indicators['rsi'].iloc[-1] >= 0
    
    def test_data_validation(self):
        """Test data validation logic"""
        # Test with empty data
        empty_data = pd.DataFrame()
        result = self.data_service.validate_data(empty_data)
        assert result is False
        
        # Test with valid data
        result = self.data_service.validate_data(self.sample_data)
        assert result is True
    
    def test_feature_engineering(self):
        """Test feature engineering"""
        from data_pipeline.processors.data_processor import DataProcessor
        processor = DataProcessor()
        
        features = processor.calculate_features(self.sample_data)
        
        # Check that features are created
        expected_features = ['price_change', 'volatility_20', 'volume_ratio']
        for feature in expected_features:
            assert feature in features.columns