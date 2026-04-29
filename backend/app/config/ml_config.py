from pydantic_settings import BaseSettings
from typing import List

class MLConfig(BaseSettings):
    # Model paths
    LSTM_MODEL_PATH: str = "app/ml_models/lstm_model.h5"
    RF_MODEL_PATH: str = "app/ml_models/random_forest.pkl"
    SVM_MODEL_PATH: str = "app/ml_models/svm_model.pkl"
    SCALER_PATH: str = "app/ml_models/scaler.pkl"
    SENTIMENT_MODEL: str = "ProsusAI/finbert"
    
    # Training config
    TRAINING_DATA_PATH: str = "training_data/"
    LSTM_EPOCHS: int = 50
    LSTM_BATCH_SIZE: int = 32
    LSTM_UNITS: int = 50
    SEQUENCE_LENGTH: int = 60
    
    # Feature engineering
    MOVING_AVERAGE_WINDOWS: List[int] = [7, 14, 30]
    LAG_FEATURES: List[int] = [1, 3, 7, 14]
    
    # Ensemble weights
    LSTM_WEIGHT: float = 0.40
    RF_WEIGHT: float = 0.35
    SVM_WEIGHT: float = 0.25
    
    # Prediction config
    PREDICTION_HORIZON: int = 30  # Days
    CONFIDENCE_THRESHOLD: float = 0.70
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # ← ADD THIS LINE - Ignores extra fields from .env

ml_config = MLConfig()
