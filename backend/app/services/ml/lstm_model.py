import numpy as np
from tensorflow import keras  # type: ignore
from tensorflow.keras.models import Sequential  # type: ignore
from tensorflow.keras.layers import LSTM, Dense, Dropout  # type: ignore
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint  # type: ignore
from typing import Tuple

class LSTMStockPredictor:
    def __init__(self, seq_length: int = 60, n_features: int = 1):
        self.seq_length = seq_length
        self.n_features = n_features
        self.model = None
        
    def build_model(self) -> keras.Model:
        """Build LSTM architecture"""
        model = Sequential([
            LSTM(50, return_sequences=True, 
                 input_shape=(self.seq_length, self.n_features)),
            Dropout(0.2),
            
            LSTM(50, return_sequences=True),
            Dropout(0.2),
            
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            
            Dense(25, activation='relu'),
            Dense(1)
        ])
        
        model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae', 'mse']
        )
        
        self.model = model
        return model
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray, y_val: np.ndarray, 
              epochs: int = 50, batch_size: int = 32):
        """Train LSTM model"""
        
        callbacks = [
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            ),
            ModelCheckpoint(
                'app/ml_models/lstm_checkpoint.h5',
                save_best_only=True
            )
        ]
        
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions"""
        return self.model.predict(X)
    
    def save_model(self, path: str):
        """Save trained model"""
        self.model.save(path)
    
    def load_model(self, path: str):
        """Load trained model"""
        self.model = keras.models.load_model(path)
