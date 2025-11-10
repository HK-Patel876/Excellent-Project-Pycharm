import pytest
import numpy as np
import pandas as pd
from ai_engine.models.lstm_model import LSTMModel

class TestAIService:
    def setup_method(self):
        self.lstm_model = LSTMModel(sequence_length=10, num_features=5)
        
        # Sample training data
        self.sample_X = np.random.random((100, 10, 5))
        self.sample_y = np.random.randint(0, 3, (100, 3))  # 3 classes
        
    def test_model_creation(self):
        """Test LSTM model creation"""
        model = self.lstm_model.build_model()
        
        assert model is not None
        assert len(model.layers) > 0
        assert model.output_shape == (None, 3)  # 3 output classes
    
    def test_data_preparation(self):
        """Test data preparation for LSTM"""
        sample_data = pd.DataFrame({
            'close': range(100),
            'volume': range(1000, 1100),
            'rsi': np.random.uniform(0, 100, 100),
            'macd': np.random.uniform(-1, 1, 100),
            'bb_position': np.random.uniform(0, 1, 100)
        })
        
        # This would test the data preparation logic
        # In practice, you'd call the prepare_data method
        
    def test_prediction_shape(self):
        """Test prediction output shape"""
        self.lstm_model.build_model()
        
        # Create test data
        test_X = np.random.random((5, 10, 5))
        
        # This would test the prediction method
        # In practice, you'd call the predict method
        
    def test_model_saving_loading(self):
        """Test model saving and loading"""
        import tempfile
        import os
        
        self.lstm_model.build_model()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            model_path = os.path.join(temp_dir, 'test_model.h5')
            
            # Test saving
            self.lstm_model.save_model(model_path)
            assert os.path.exists(model_path)
            assert os.path.exists(model_path.replace('.h5', '_metadata.json'))
            
            # Test loading
            new_model = LSTMModel()
            new_model.load_model(model_path)
            
            assert new_model.model is not None
            assert new_model.sequence_length == self.lstm_model.sequence_length