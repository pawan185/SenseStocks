import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from typing import Dict, List
import joblib

class FeatureEngineer:
    def __init__(self):
        self.scaler = StandardScaler()
        
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create all features for ML models"""
        df = df.copy()
        
        # Technical indicators
        df = self._add_moving_averages(df)
        df = self._add_volatility_features(df)
        df = self._add_momentum_features(df)
        df = self._add_lag_features(df)
        
        return df
    
    def _add_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add moving average features"""
        for window in [7, 14, 30]:
            df[f'MA_{window}'] = df['close'].rolling(window=window).mean()
            df[f'MA_{window}_diff'] = df['close'] - df[f'MA_{window}']
        
        # Exponential moving averages
        df['EMA_12'] = df['close'].ewm(span=12).mean()
        df['EMA_26'] = df['close'].ewm(span=26).mean()
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        
        return df
    
    def _add_volatility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volatility indicators"""
        df['volatility_7'] = df['close'].rolling(window=7).std()
        df['volatility_30'] = df['close'].rolling(window=30).std()
        
        # Bollinger Bands
        df['BB_upper'] = df['MA_30'] + (2 * df['volatility_30'])
        df['BB_lower'] = df['MA_30'] - (2 * df['volatility_30'])
        df['BB_width'] = df['BB_upper'] - df['BB_lower']
        
        return df
    
    def _add_momentum_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add momentum indicators"""
        # Rate of change
        df['ROC'] = df['close'].pct_change(periods=10)
        
        # RSI (Relative Strength Index)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        return df
    
    def _add_lag_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add lagged features"""
        for lag in [1, 3, 7, 14]:
            df[f'close_lag_{lag}'] = df['close'].shift(lag)
            df[f'volume_lag_{lag}'] = df['volume'].shift(lag)
        
        return df
    
    def create_sequences(self, data: np.ndarray, seq_length: int = 60):
        """Create sequences for LSTM"""
        X, y = [], []
        for i in range(len(data) - seq_length):
            X.append(data[i:i+seq_length])
            y.append(data[i+seq_length])
        return np.array(X), np.array(y)
    
    def normalize_features(self, X: pd.DataFrame, fit: bool = True):
        """Normalize features"""
        if fit:
            scaled = self.scaler.fit_transform(X)
        else:
            scaled = self.scaler.transform(X)
        return scaled
    
    def save_scaler(self, path: str):
        """Save fitted scaler"""
        joblib.dump(self.scaler, path)
    
    def load_scaler(self, path: str):
        """Load fitted scaler"""
        self.scaler = joblib.load(path)
