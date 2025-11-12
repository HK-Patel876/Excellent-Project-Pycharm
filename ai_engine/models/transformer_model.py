"""Transformer model with guarded TensorFlow dependency.

When TensorFlow isn't installed this module still imports cleanly but
will raise informative errors when trying to build/train/load models.
"""
import numpy as np
import pandas as pd
import json
import os
from typing import Tuple, Optional

try:
    import tensorflow as tf
    from tensorflow.keras.models import Model, load_model
    from tensorflow.keras.layers import (Dense, Dropout, LayerNormalization, MultiHeadAttention, 
                                       Input, GlobalAveragePooling1D)
    from tensorflow.keras.optimizers import Adam
    HAS_TF = True
except Exception:
    tf = None
    Model = load_model = None
    Dense = Dropout = LayerNormalization = MultiHeadAttention = Input = GlobalAveragePooling1D = None
    Adam = None
    HAS_TF = False


if HAS_TF:
    class TransformerBlock(tf.keras.layers.Layer):
        def __init__(self, embed_dim, num_heads, ff_dim, rate=0.1):
            super(TransformerBlock, self).__init__()
            self.att = MultiHeadAttention(num_heads=num_heads, key_dim=embed_dim)
            self.ffn = tf.keras.Sequential([
                Dense(ff_dim, activation="relu"),
                Dense(embed_dim),
            ])
            self.layernorm1 = LayerNormalization(epsilon=1e-6)
            self.layernorm2 = LayerNormalization(epsilon=1e-6)
            self.dropout1 = Dropout(rate)
            self.dropout2 = Dropout(rate)

        def call(self, inputs, training=False):
            attn_output = self.att(inputs, inputs)
            attn_output = self.dropout1(attn_output, training=training)
            out1 = self.layernorm1(inputs + attn_output)
            ffn_output = self.ffn(out1)
            ffn_output = self.dropout2(ffn_output, training=training)
            return self.layernorm2(out1 + ffn_output)
else:
    TransformerBlock = None


class TransformerModel:
    def __init__(self, sequence_length: int = 60, num_features: int = 9, 
                 embed_dim: int = 32, num_heads: int = 4, ff_dim: int = 64):
        self.sequence_length = sequence_length
        self.num_features = num_features
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.ff_dim = ff_dim
        self.model = None

    def build_model(self, learning_rate: float = 0.001):
        if not HAS_TF:
            raise RuntimeError("TensorFlow not available; cannot build Transformer model")
        inputs = Input(shape=(self.sequence_length, self.num_features))
        x = Dense(self.embed_dim)(inputs)
        transformer_block = TransformerBlock(self.embed_dim, self.num_heads, self.ff_dim)
        x = transformer_block(x)
        x = GlobalAveragePooling1D()(x)
        x = Dense(32, activation="relu")(x)
        x = Dropout(0.3)(x)
        x = Dense(16, activation="relu")(x)
        outputs = Dense(3, activation="softmax")(x)
        model = Model(inputs=inputs, outputs=outputs)
        optimizer = Adam(learning_rate=learning_rate)
        model.compile(optimizer=optimizer, loss='categorical_crossentropy', metrics=['accuracy'])
        self.model = model
        return model

    def train(self, X_train: np.ndarray, y_train: np.ndarray, X_val: np.ndarray = None, y_val: np.ndarray = None, epochs: int = 100, batch_size: int = 32) -> dict:
        if not HAS_TF:
            return {'error': 'TensorFlow not installed; training skipped'}
        if self.model is None:
            self.build_model()
        callbacks = [
            tf.keras.callbacks.EarlyStopping(patience=15, restore_best_weights=True),
            tf.keras.callbacks.ReduceLROnPlateau(patience=10, factor=0.5, min_lr=1e-7)
        ]
        validation_data = (X_val, y_val) if X_val is not None else None
        history = self.model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size, validation_data=validation_data, callbacks=callbacks, verbose=0, shuffle=False)
        return history.history

    def predict(self, X: np.ndarray):
        if not HAS_TF or self.model is None:
            raise ValueError("Model not trained or TensorFlow not available")
        predictions = self.model.predict(X)
        classes = np.argmax(predictions, axis=1)
        confidence = np.max(predictions, axis=1)
        return classes, confidence

    async def train_on_new_data(self, symbol: str, data: pd.DataFrame):
        try:
            from data_pipeline.processors.data_processor import DataProcessor
            processor = DataProcessor()
            data_with_features = processor.calculate_features(data)
            X = processor.prepare_for_ai(data_with_features, self.sequence_length)
            y = self._prepare_labels(data_with_features)
            if len(X) > 0 and len(y) > 0:
                self.train(X, y, epochs=50, batch_size=32)
                model_path = f"ai_engine/models/saved_models/transformer_{symbol}.h5"
                self.save_model(model_path)
                return True
            return False
        except Exception as e:
            print(f"Error training Transformer model for {symbol}: {e}")
            return False

    def _prepare_labels(self, data: pd.DataFrame, prediction_horizon: int = 5) -> np.ndarray:
        price_changes = data['close'].pct_change(prediction_horizon).shift(-prediction_horizon)
        labels = []
        for change in price_changes:
            if change > 0.02:
                labels.append([1, 0, 0])
            elif change < -0.02:
                labels.append([0, 1, 0])
            else:
                labels.append([0, 0, 1])
        return np.array(labels)

    def save_model(self, filepath: str):
        if self.model is not None:
            if not HAS_TF:
                raise RuntimeError("TensorFlow not available; cannot save model")
            self.model.save(filepath)
            metadata = {'sequence_length': self.sequence_length, 'num_features': self.num_features, 'embed_dim': self.embed_dim, 'num_heads': self.num_heads, 'ff_dim': self.ff_dim}
            metadata_path = filepath.replace('.h5', '_metadata.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f)

    def load_model(self, filepath: str):
        if not HAS_TF:
            raise RuntimeError("TensorFlow not available; cannot load model")
        self.model = load_model(filepath, custom_objects={'TransformerBlock': TransformerBlock})
        metadata_path = filepath.replace('.h5', '_metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
                self.sequence_length = metadata['sequence_length']
                self.num_features = metadata['num_features']
                self.embed_dim = metadata['embed_dim']
                self.num_heads = metadata['num_heads']
                self.ff_dim = metadata['ff_dim']