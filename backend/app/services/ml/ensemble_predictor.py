import numpy as np
import joblib
from tensorflow import keras
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from typing import Dict, Tuple
from app.config.ml_config import ml_config

class EnsemblePredictor:
    def __init__(self):
        self.lstm_model = None
        self.rf_model = None
        self.svm_model = None
        self.scaler = None
        
    def load_models(self):
        """Load all trained models"""
        try:
            self.lstm_model = keras.models.load_model(ml_config.LSTM_MODEL_PATH)
            self.rf_model = joblib.load(ml_config.RF_MODEL_PATH)
            self.svm_model = joblib.load(ml_config.SVM_MODEL_PATH)
            self.scaler = joblib.load(ml_config.SCALER_PATH)
            return True
        except Exception as e:
            print(f"Error loading models: {e}")
            return False
    
    def predict_with_ensemble(self, X_lstm: np.ndarray, X_traditional: np.ndarray) -> Dict:
        """Make ensemble prediction with confidence scores"""
        
        # Individual predictions
        lstm_pred = self.lstm_model.predict(X_lstm, verbose=0)
        rf_pred = self.rf_model.predict(X_traditional)
        svm_pred = self.svm_model.predict(X_traditional)
        
        # Weighted ensemble prediction
        final_prediction = (
            ml_config.LSTM_WEIGHT * lstm_pred.flatten() +
            ml_config.RF_WEIGHT * rf_pred +
            ml_config.SVM_WEIGHT * svm_pred
        )
        
        # Calculate confidence score
        confidence_data = self._calculate_confidence(
            lstm_pred.flatten(), rf_pred, svm_pred
        )
        
        return {
            'final_prediction': float(final_prediction[0]),
            'individual_predictions': {
                'lstm': float(lstm_pred[0][0]),
                'random_forest': float(rf_pred[0]),
                'svm': float(svm_pred[0])
            },
            'confidence_score': confidence_data['overall_confidence'],
            'confidence_breakdown': confidence_data
        }
    
    def _calculate_confidence(self, lstm_pred: np.ndarray, 
                            rf_pred: np.ndarray, 
                            svm_pred: np.ndarray) -> Dict:
        """Calculate confidence based on model agreement"""
        
        predictions = np.array([lstm_pred[0], rf_pred[0], svm_pred[0]])
        
        # Standard deviation (lower = higher agreement = higher confidence)
        std_dev = np.std(predictions)
        mean_pred = np.mean(predictions)
        
        # Coefficient of variation
        cv = std_dev / mean_pred if mean_pred != 0 else 1
        
        # Overall confidence (inverse of CV, normalized)
        overall_confidence = 1 / (1 + cv)
        
        # Individual model confidences (placeholder - can be enhanced)
        lstm_confidence = 0.95  # Can be from model's internal metrics
        rf_confidence = 0.90
        svm_confidence = 0.85
        
        # Model agreement score
        max_diff = np.max(predictions) - np.min(predictions)
        agreement = 1 - (max_diff / mean_pred) if mean_pred != 0 else 0
        
        return {
            'lstm_confidence': float(lstm_confidence),
            'rf_confidence': float(rf_confidence),
            'svm_confidence': float(svm_confidence),
            'overall_confidence': float(overall_confidence),
            'model_agreement': float(agreement)
        }
    
    def get_recommendation(self, predicted_price: float, 
                          current_price: float, 
                          confidence: float) -> Tuple[str, str]:
        """Generate trading recommendation"""
        
        price_change_pct = ((predicted_price - current_price) / current_price) * 100
        
        # Risk level
        if confidence >= 0.80:
            risk = "Low"
        elif confidence >= 0.65:
            risk = "Medium"
        else:
            risk = "High"
        
        # Recommendation
        if confidence < ml_config.CONFIDENCE_THRESHOLD:
            recommendation = "Hold - Low Confidence"
        elif price_change_pct > 5:
            recommendation = "Strong Buy"
        elif price_change_pct > 2:
            recommendation = "Buy"
        elif price_change_pct < -5:
            recommendation = "Strong Sell"
        elif price_change_pct < -2:
            recommendation = "Sell"
        else:
            recommendation = "Hold"
        
        return risk, recommendation
