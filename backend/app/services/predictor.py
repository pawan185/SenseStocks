# from typing import Dict, Any, Optional
# import numpy as np
# import pandas as pd
# import logging
# from datetime import datetime, timedelta
# import os

# # Import ML components (lazy loading to avoid errors if models not trained yet)
# try:
#     from app.services.ml.ensemble_predictor import EnsemblePredictor
#     from app.services.ml.feature_engineering import FeatureEngineer
#     ML_AVAILABLE = True
# except ImportError:
#     ML_AVAILABLE = False
#     logging.warning("ML modules not available. Using rule-based prediction only.")

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)


# class StockPredictor:
#     """
#     Enhanced AI prediction using:
#     - Rule-based analysis (existing)
#     - ML Ensemble models (LSTM, Random Forest, SVM)
#     - Hybrid combination of both approaches
#     """
    
#     def __init__(self):
#         # ML components (lazy loading)
#         self.ensemble_predictor = None
#         self.feature_engineer = None
#         self.models_loaded = False
        
#         # Try to load ML models
#         if ML_AVAILABLE:
#             self._try_load_ml_models()
    
#     def _try_load_ml_models(self):
#         """Attempt to load ML models (non-blocking)"""
#         try:
#             self.ensemble_predictor = EnsemblePredictor()
#             self.feature_engineer = FeatureEngineer()
            
#             # Check if model files exist
#             model_dir = "app/ml_models"
#             required_files = ['lstm_model.h5', 'random_forest.pkl', 'svm_model.pkl', 'scaler.pkl']
            
#             if all(os.path.exists(f"{model_dir}/{f}") for f in required_files):
#                 self.models_loaded = self.ensemble_predictor.load_models()
#                 if self.models_loaded:
#                     self.feature_engineer.load_scaler('app/ml_models/scaler.pkl')
#                     logger.info("✓ ML models loaded successfully")
#             else:
#                 logger.warning("ML model files not found. Run training script first.")
                
#         except Exception as e:
#             logger.error(f"Failed to load ML models: {e}")
#             self.models_loaded = False
    
#     def predict(
#         self,
#         extracted_data: Dict[str, Any],
#         sentiment: Dict[str, Any],
#         fundamental_analysis: Dict[str, Any],
#         technical_analysis: Dict[str, Any],
#         historical_data: Optional[Dict[str, Any]] = None
#     ) -> Dict[str, Any]:
#         """
#         Make comprehensive prediction using rule-based + ML models
        
#         Args:
#             extracted_data: Extracted company data
#             sentiment: Sentiment analysis results
#             fundamental_analysis: Fundamental scores
#             technical_analysis: Technical indicators
#             historical_data: Historical price data (optional, for ML)
        
#         Returns:
#             Comprehensive prediction with confidence scores
#         """
        
#         # Always get rule-based prediction
#         rule_based_result = self._predict_rule_based(
#             extracted_data, sentiment, fundamental_analysis, technical_analysis
#         )
        
#         # Try ML prediction if available and historical data provided
#         ml_result = None
#         if self.models_loaded and historical_data:
#             ml_result = self._predict_ml(
#                 historical_data, fundamental_analysis, technical_analysis, sentiment
#             )
        
#         # Combine predictions
#         if ml_result:
#             final_result = self._combine_predictions(rule_based_result, ml_result)
#             final_result['prediction_method'] = 'hybrid'
#         else:
#             final_result = rule_based_result
#             final_result['prediction_method'] = 'rule_based'
#             if not self.models_loaded:
#                 final_result['ml_status'] = 'Models not loaded. Run training first.'
        
#         return final_result
    
#     def _predict_rule_based(
#         self,
#         extracted_data: Dict[str, Any],
#         sentiment: Dict[str, Any],
#         fundamental_analysis: Dict[str, Any],
#         technical_analysis: Dict[str, Any]
#     ) -> Dict[str, Any]:
#         """
#         Original rule-based prediction logic
#         """
#         confidence = 0
#         reasons = []
        
#         # Factor 1: Fundamental Analysis (40%)
#         fundamental_score = fundamental_analysis.get('health_score', 50)
#         fundamental_weight = (fundamental_score / 100) * 40
#         confidence += fundamental_weight
        
#         if fundamental_score >= 75:
#             reasons.append(f"Strong fundamentals (Score: {fundamental_score}/100)")
#         elif fundamental_score >= 55:
#             reasons.append(f"Good fundamentals (Score: {fundamental_score}/100)")
#         else:
#             reasons.append(f"Weak fundamentals (Score: {fundamental_score}/100)")
        
#         # Factor 2: Technical Analysis (30%)
#         technical_score = technical_analysis.get('technical_score', 50)
#         technical_weight = (technical_score / 100) * 30
#         confidence += technical_weight
        
#         tech_signal = technical_analysis.get('technical_signal', 'Neutral')
#         reasons.append(f"Technical signal: {tech_signal}")
        
#         # Factor 3: Sentiment Analysis (20%)
#         sentiment_score = sentiment.get('confidence', 50)
#         sentiment_type = sentiment.get('sentiment', 'Neutral')
        
#         if sentiment_type == 'Bullish':
#             confidence += 20
#             reasons.append("Positive market sentiment")
#         elif sentiment_type == 'Bearish':
#             confidence += 5
#             reasons.append("Negative market sentiment")
#         else:
#             confidence += 10
#             reasons.append("Neutral market sentiment")
        
#         # Factor 4: Growth & Revenue (10%)
#         growth_str = extracted_data.get('growth', '+0%')
#         try:
#             growth = float(growth_str.replace('%', '').replace('+', ''))
#             if growth >= 15:
#                 confidence += 10
#                 reasons.append(f"High growth rate ({growth}%)")
#             elif growth >= 5:
#                 confidence += 7
#                 reasons.append(f"Positive growth ({growth}%)")
#             elif growth < 0:
#                 confidence -= 5
#                 reasons.append(f"Negative growth ({growth}%)")
#         except:
#             pass
        
#         # Normalize confidence (0-100)
#         confidence = max(0, min(100, int(confidence)))
        
#         # Make prediction
#         if confidence >= 65:
#             prediction = "HOLD"
#             action_color = "green"
#             recommendation = "Good investment opportunity. Consider holding position."
#         else:
#             prediction = "NOT HOLD"
#             action_color = "red"
#             recommendation = "Weak indicators. Consider avoiding or exiting."
        
#         return {
#             'prediction': prediction,
#             'confidence': confidence,
#             'reasons': reasons,
#             'action_color': action_color,
#             'recommendation': recommendation,
#             'breakdown': {
#                 'fundamental_score': fundamental_score,
#                 'technical_score': technical_score,
#                 'sentiment_score': sentiment_score,
#                 'overall_grade': fundamental_analysis.get('investment_grade', 'N/A')
#             }
#         }
    
#     def _predict_ml(
#         self,
#         historical_data: Dict[str, Any],
#         fundamental_analysis: Dict[str, Any],
#         technical_analysis: Dict[str, Any],
#         sentiment: Dict[str, Any]
#     ) -> Optional[Dict[str, Any]]:
#         """
#         ML-based prediction using ensemble models
#         """
#         try:
#             # Prepare historical data
#             if isinstance(historical_data, dict):
#                 df_historical = pd.DataFrame(historical_data)
#             else:
#                 df_historical = historical_data
            
#             # Ensure required columns
#             if 'close' not in df_historical.columns:
#                 logger.warning("Historical data missing 'close' column")
#                 return None
            
#             # Feature engineering
#             df_features = self.feature_engineer.create_features(df_historical)
            
#             if len(df_features) < 60:
#                 logger.warning("Insufficient historical data for ML prediction (need 60+ days)")
#                 return None
            
#             # Prepare LSTM input (sequences)
#             lstm_features = df_features[['close']].values
#             X_lstm, _ = self.feature_engineer.create_sequences(lstm_features, seq_length=60)
#             X_lstm = X_lstm[-1:]  # Last sequence for prediction
            
#             # Prepare traditional ML input
#             feature_cols = [col for col in df_features.columns 
#                           if col not in ['close', 'date', 'symbol']]
#             X_traditional = df_features[feature_cols].iloc[-1:].values
#             X_traditional = self.feature_engineer.scaler.transform(X_traditional)
            
#             # Get ensemble prediction
#             prediction_result = self.ensemble_predictor.predict_with_ensemble(
#                 X_lstm, X_traditional
#             )
            
#             # Current price
#             current_price = df_historical['close'].iloc[-1]
#             predicted_price = prediction_result['final_prediction']
#             price_change_pct = ((predicted_price - current_price) / current_price) * 100
            
#             # Get recommendation
#             risk_level, recommendation = self.ensemble_predictor.get_recommendation(
#                 predicted_price, current_price, prediction_result['confidence_score']
#             )
            
#             # Calculate ML confidence (0-100)
#             ml_confidence = int(prediction_result['confidence_score'] * 100)
            
#             # Determine ML prediction
#             if price_change_pct > 2 and ml_confidence >= 70:
#                 ml_prediction = "HOLD"
#             elif price_change_pct < -2:
#                 ml_prediction = "NOT HOLD"
#             else:
#                 ml_prediction = "HOLD" if ml_confidence >= 65 else "NOT HOLD"
            
#             return {
#                 'prediction': ml_prediction,
#                 'confidence': ml_confidence,
#                 'current_price': float(current_price),
#                 'predicted_price': float(predicted_price),
#                 'price_change_pct': float(price_change_pct),
#                 'risk_level': risk_level,
#                 'recommendation': recommendation,
#                 'individual_predictions': prediction_result['individual_predictions'],
#                 'confidence_breakdown': prediction_result['confidence_breakdown'],
#                 'prediction_horizon': '30 days'
#             }
            
#         except Exception as e:
#             logger.error(f"ML prediction failed: {e}")
#             return None
    
#     def _combine_predictions(
#         self, 
#         rule_based: Dict[str, Any], 
#         ml_result: Dict[str, Any]
#     ) -> Dict[str, Any]:
#         """
#         Combine rule-based and ML predictions using weighted ensemble
        
#         Strategy:
#         - 60% ML weight (data-driven)
#         - 40% Rule-based weight (expert knowledge)
#         """
        
#         # Weights
#         ml_weight = 0.60
#         rule_weight = 0.40
        
#         # Calculate combined confidence
#         combined_confidence = (
#             ml_result['confidence'] * ml_weight +
#             rule_based['confidence'] * rule_weight
#         )
        
#         # Determine if predictions agree
#         predictions_agree = (rule_based['prediction'] == ml_result['prediction'])
        
#         # Final prediction logic
#         if predictions_agree:
#             # Both agree - use agreed prediction with boosted confidence
#             final_prediction = rule_based['prediction']
#             confidence_boost = 1.15  # 15% boost for agreement
#             final_confidence = min(int(combined_confidence * confidence_boost), 100)
#             agreement_status = "✓ Models agree"
#         else:
#             # Disagree - use ML (higher weight) but reduce confidence
#             final_prediction = ml_result['prediction']
#             confidence_penalty = 0.85  # 15% reduction for disagreement
#             final_confidence = int(combined_confidence * confidence_penalty)
#             agreement_status = "⚠ Models disagree - using ML prediction"
        
#         # Determine action color
#         if final_confidence >= 75:
#             action_color = "green"
#         elif final_confidence >= 50:
#             action_color = "yellow"
#         else:
#             action_color = "red"
        
#         # Generate comprehensive recommendation
#         recommendation = self._generate_recommendation(
#             final_prediction, 
#             final_confidence, 
#             ml_result,
#             rule_based,
#             predictions_agree
#         )
        
#         # Combine reasons
#         combined_reasons = [
#             f"ML Prediction: {ml_result['prediction']} ({ml_result['confidence']}% confidence)",
#             f"Rule-based: {rule_based['prediction']} ({rule_based['confidence']}% confidence)",
#             agreement_status
#         ] + rule_based['reasons'][:2]  # Add top 2 rule-based reasons
        
#         return {
#             'prediction': final_prediction,
#             'confidence': final_confidence,
#             'reasons': combined_reasons,
#             'action_color': action_color,
#             'recommendation': recommendation,
#             'breakdown': {
#                 **rule_based['breakdown'],
#                 'ml_confidence': ml_result['confidence'],
#                 'price_prediction': f"₹{ml_result['predicted_price']:.2f}",
#                 'expected_change': f"{ml_result['price_change_pct']:.2f}%",
#                 'risk_level': ml_result['risk_level'],
#                 'predictions_agree': predictions_agree
#             },
#             'ml_details': {
#                 'current_price': ml_result['current_price'],
#                 'predicted_price': ml_result['predicted_price'],
#                 'price_change_pct': ml_result['price_change_pct'],
#                 'individual_models': ml_result['individual_predictions'],
#                 'confidence_breakdown': ml_result['confidence_breakdown'],
#                 'prediction_horizon': ml_result['prediction_horizon']
#             },
#             'rule_based_result': {
#                 'prediction': rule_based['prediction'],
#                 'confidence': rule_based['confidence']
#             }
#         }
    
#     def _generate_recommendation(
#         self,
#         prediction: str,
#         confidence: int,
#         ml_result: Dict,
#         rule_based: Dict,
#         agree: bool
#     ) -> str:
#         """Generate detailed recommendation text"""
        
#         if prediction == "HOLD":
#             if confidence >= 80:
#                 strength = "Strong"
#                 action = "Strongly consider holding or accumulating"
#             elif confidence >= 65:
#                 strength = "Moderate"
#                 action = "Consider holding position"
#             else:
#                 strength = "Weak"
#                 action = "Hold with caution"
            
#             base_rec = f"{strength} HOLD signal. {action}."
#         else:
#             if confidence >= 80:
#                 strength = "Strong"
#                 action = "Consider exiting or avoiding"
#             elif confidence >= 65:
#                 strength = "Moderate"
#                 action = "Exercise caution, may want to reduce exposure"
#             else:
#                 strength = "Weak"
#                 action = "Monitor closely before making decisions"
            
#             base_rec = f"{strength} NOT HOLD signal. {action}."
        
#         # Add ML insights
#         if ml_result:
#             price_change = ml_result['price_change_pct']
#             if abs(price_change) > 5:
#                 base_rec += f" ML models predict {abs(price_change):.1f}% {'increase' if price_change > 0 else 'decrease'} in 30 days."
        
#         # Add agreement status
#         if agree:
#             base_rec += " Both ML and rule-based models agree, increasing confidence."
#         else:
#             base_rec += " Note: ML and traditional analysis show different signals."
        
#         return base_rec
    
#     def get_model_status(self) -> Dict[str, Any]:
#         """Get status of prediction models"""
#         return {
#             'ml_available': ML_AVAILABLE,
#             'models_loaded': self.models_loaded,
#             'ensemble_predictor': self.ensemble_predictor is not None,
#             'feature_engineer': self.feature_engineer is not None,
#             'prediction_methods': ['rule_based', 'ml_ensemble', 'hybrid'] if self.models_loaded else ['rule_based']
#         }

from typing import Dict, Any, Optional
import numpy as np
import pandas as pd
import logging
from datetime import datetime, timedelta
import os

# Import ML components (lazy loading to avoid errors if models not trained yet)
try:
    from app.services.ml.ensemble_predictor import EnsemblePredictor
    from app.services.ml.feature_engineering import FeatureEngineer
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    logging.warning("ML modules not available. Using rule-based prediction only.")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StockPredictor:
    """
    Enhanced AI prediction using:
    - Rule-based analysis (existing)
    - Document-based ML (RF + GB)
    - Ensemble ML models (LSTM, Random Forest, SVM)
    - Hybrid combination of approaches
    """
    
    def __init__(self):
        # ML components (lazy loading)
        self.ensemble_predictor = None
        self.feature_engineer = None
        
        # Document-based ML
        self.rf_model = None
        self.gb_model = None
        self.scaler_doc = None
        self.feature_names = None
        
        self.models_loaded = False
        self.model_type = None  # 'document', 'ensemble', or None
        
        # Try to load ML models
        if ML_AVAILABLE or True:  # Always try document models
            self._try_load_ml_models()
    
    def _try_load_ml_models(self):
        """Attempt to load ML models (non-blocking) - supports both types"""
        try:
            model_dir = "app/ml_models"
            
            # Try document-based models first (simpler, works with PDF features)
            if os.path.exists(f"{model_dir}/document_rf.pkl"):
                logger.info("Loading document-based ML models...")
                import joblib
                
                self.rf_model = joblib.load(f"{model_dir}/document_rf.pkl")
                self.gb_model = joblib.load(f"{model_dir}/document_gb.pkl")
                self.scaler_doc = joblib.load(f"{model_dir}/document_scaler.pkl")
                self.feature_names = joblib.load(f"{model_dir}/feature_names.pkl")
                self.models_loaded = True
                self.model_type = 'document'
                logger.info("✓ Document ML models loaded successfully")
                return
            
            # Try LSTM/ensemble models (needs historical data)
            if ML_AVAILABLE:
                logger.info("Attempting to load ensemble ML models...")
                self.ensemble_predictor = EnsemblePredictor()
                self.feature_engineer = FeatureEngineer()
                
                required_files = ['lstm_model.h5', 'random_forest.pkl', 'svm_model.pkl', 'scaler.pkl']
                
                if all(os.path.exists(f"{model_dir}/{f}") for f in required_files):
                    self.models_loaded = self.ensemble_predictor.load_models()
                    if self.models_loaded:
                        self.feature_engineer.load_scaler('app/ml_models/scaler.pkl')
                        self.model_type = 'ensemble'
                        logger.info("✓ Ensemble ML models loaded successfully")
                        return
            
            # No models found
            logger.warning("⚠️ ML models not found")
            logger.info("💡 Quick start: python train_document_ml.py (30 seconds)")
            logger.info("💡 Advanced: python -m app.training.train_models (15 minutes)")
                
        except Exception as e:
            logger.error(f"Failed to load ML models: {e}")
            self.models_loaded = False
    
    def predict(
        self,
        extracted_data: Dict[str, Any],
        sentiment: Dict[str, Any],
        fundamental_analysis: Dict[str, Any],
        technical_analysis: Dict[str, Any],
        historical_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make comprehensive prediction using rule-based + ML models
        
        Args:
            extracted_data: Extracted company data from PDF
            sentiment: Sentiment analysis results
            fundamental_analysis: Fundamental scores
            technical_analysis: Technical indicators
            historical_data: Historical price data (optional, for ensemble ML)
        
        Returns:
            Comprehensive prediction with confidence scores
        """
        
        # Always get rule-based prediction
        rule_based_result = self._predict_rule_based(
            extracted_data, sentiment, fundamental_analysis, technical_analysis
        )
        
        # Try ML prediction if available
        ml_result = None
        
        if self.models_loaded:
            if self.model_type == 'document':
                # Use document-based ML (works with PDF features)
                ml_result = self._predict_ml_document(
                    extracted_data, sentiment, fundamental_analysis, technical_analysis
                )
            elif self.model_type == 'ensemble' and historical_data:
                # Use ensemble ML (needs historical data)
                ml_result = self._predict_ml(
                    historical_data, fundamental_analysis, technical_analysis, sentiment
                )
        
        # Combine predictions if ML worked
        if ml_result:
            final_result = self._combine_predictions(rule_based_result, ml_result)
            final_result['prediction_method'] = 'hybrid'
        else:
            final_result = rule_based_result
            final_result['prediction_method'] = 'rule_based'
            if not self.models_loaded:
                final_result['ml_status'] = 'Models not loaded. Run training first.'
            elif self.model_type == 'ensemble' and not historical_data:
                final_result['ml_status'] = 'No historical data provided for ensemble ML.'
        
        return final_result
    
    def _predict_ml_document(
        self,
        extracted_data: Dict[str, Any],
        sentiment: Dict[str, Any],
        fundamental_analysis: Dict[str, Any],
        technical_analysis: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """ML prediction using document features (RF + GB)"""
        
        if not (self.rf_model and self.gb_model):
            return None
        
        try:
            # Prepare features from extracted data
            fundamental_score = fundamental_analysis.get('health_score', 50)
            technical_score = technical_analysis.get('technical_score', 50)
            sentiment_score = sentiment.get('confidence', 50)
            
            growth_str = extracted_data.get('growth', '+0%')
            try:
                growth_rate = float(growth_str.replace('%', '').replace('+', ''))
            except:
                growth_rate = 0
            
            revenue = 1000  # Default
            
            features = np.array([[
                fundamental_score,
                technical_score,
                sentiment_score,
                growth_rate,
                revenue
            ]])
            
            # Scale and predict
            features_scaled = self.scaler_doc.transform(features)
            
            rf_pred = self.rf_model.predict(features_scaled)[0]
            rf_proba = self.rf_model.predict_proba(features_scaled)[0]
            
            gb_pred = self.gb_model.predict(features_scaled)[0]
            gb_proba = self.gb_model.predict_proba(features_scaled)[0]
            
            # Ensemble: Average probabilities
            avg_proba = (rf_proba + gb_proba) / 2
            final_pred = 1 if avg_proba[1] >= 0.5 else 0
            confidence = int(max(avg_proba) * 100)
            
            # Boost confidence if models agree
            if rf_pred == gb_pred:
                confidence = min(confidence + 10, 100)
            
            return {
                'prediction': 'HOLD' if final_pred == 1 else 'NOT HOLD',
                'confidence': confidence,
                'model_type': 'document_ml'
            }
            
        except Exception as e:
            logger.error(f"Document ML prediction failed: {e}")
            return None
    
    def _predict_rule_based(
        self,
        extracted_data: Dict[str, Any],
        sentiment: Dict[str, Any],
        fundamental_analysis: Dict[str, Any],
        technical_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Original rule-based prediction logic using PDF data
        """
        confidence = 0
        reasons = []
        
        # Factor 1: Fundamental Analysis (40%)
        fundamental_score = fundamental_analysis.get('health_score', 50)
        fundamental_weight = (fundamental_score / 100) * 40
        confidence += fundamental_weight
        
        if fundamental_score >= 75:
            reasons.append(f"Strong fundamentals (Score: {fundamental_score}/100)")
        elif fundamental_score >= 55:
            reasons.append(f"Good fundamentals (Score: {fundamental_score}/100)")
        else:
            reasons.append(f"Weak fundamentals (Score: {fundamental_score}/100)")
        
        # Factor 2: Technical Analysis (30%)
        technical_score = technical_analysis.get('technical_score', 50)
        technical_weight = (technical_score / 100) * 30
        confidence += technical_weight
        
        tech_signal = technical_analysis.get('technical_signal', 'Neutral')
        reasons.append(f"Technical signal: {tech_signal}")
        
        # Factor 3: Sentiment Analysis (20%)
        sentiment_score = sentiment.get('confidence', 50)
        sentiment_type = sentiment.get('sentiment', 'Neutral')
        
        if sentiment_type == 'Bullish':
            confidence += 20
            reasons.append("Positive market sentiment")
        elif sentiment_type == 'Bearish':
            confidence += 5
            reasons.append("Negative market sentiment")
        else:
            confidence += 10
            reasons.append("Neutral market sentiment")
        
        # Factor 4: Growth & Revenue (10%)
        growth_str = extracted_data.get('growth', '+0%')
        try:
            growth = float(growth_str.replace('%', '').replace('+', ''))
            if growth >= 15:
                confidence += 10
                reasons.append(f"High growth rate ({growth}%)")
            elif growth >= 5:
                confidence += 7
                reasons.append(f"Positive growth ({growth}%)")
            elif growth < 0:
                confidence -= 5
                reasons.append(f"Negative growth ({growth}%)")
        except:
            pass
        
        # Normalize confidence (0-100)
        confidence = max(0, min(100, int(confidence)))
        
        # Make prediction
        if confidence >= 65:
            prediction = "HOLD"
            action_color = "green"
            recommendation = "Good investment opportunity. Consider holding position."
        else:
            prediction = "NOT HOLD"
            action_color = "red"
            recommendation = "Weak indicators. Consider avoiding or exiting."
        
        return {
            'prediction': prediction,
            'confidence': confidence,
            'reasons': reasons,
            'action_color': action_color,
            'recommendation': recommendation,
            'breakdown': {
                'fundamental_score': fundamental_score,
                'technical_score': technical_score,
                'sentiment_score': sentiment_score,
                'overall_grade': fundamental_analysis.get('investment_grade', 'N/A')
            }
        }
    
    def _predict_ml(
        self,
        historical_data: Dict[str, Any],
        fundamental_analysis: Dict[str, Any],
        technical_analysis: Dict[str, Any],
        sentiment: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        ML-based prediction using ensemble models (LSTM, RF, SVM)
        """
        try:
            # Prepare historical data
            if isinstance(historical_data, dict):
                df_historical = pd.DataFrame(historical_data)
            else:
                df_historical = historical_data
            
            # Ensure required columns
            if 'close' not in df_historical.columns:
                logger.warning("Historical data missing 'close' column")
                return None
            
            # Feature engineering
            df_features = self.feature_engineer.create_features(df_historical)
            
            if len(df_features) < 60:
                logger.warning("Insufficient historical data for ML prediction (need 60+ days)")
                return None
            
            # Prepare LSTM input (sequences)
            lstm_features = df_features[['close']].values
            X_lstm, _ = self.feature_engineer.create_sequences(lstm_features, seq_length=60)
            X_lstm = X_lstm[-1:]  # Last sequence for prediction
            
            # Prepare traditional ML input
            feature_cols = [col for col in df_features.columns 
                          if col not in ['close', 'date', 'symbol']]
            X_traditional = df_features[feature_cols].iloc[-1:].values
            X_traditional = self.feature_engineer.scaler.transform(X_traditional)
            
            # Get ensemble prediction
            prediction_result = self.ensemble_predictor.predict_with_ensemble(
                X_lstm, X_traditional
            )
            
            # Current price
            current_price = df_historical['close'].iloc[-1]
            predicted_price = prediction_result['final_prediction']
            price_change_pct = ((predicted_price - current_price) / current_price) * 100
            
            # Get recommendation
            risk_level, recommendation = self.ensemble_predictor.get_recommendation(
                predicted_price, current_price, prediction_result['confidence_score']
            )
            
            # Calculate ML confidence (0-100)
            ml_confidence = int(prediction_result['confidence_score'] * 100)
            
            # Determine ML prediction
            if price_change_pct > 2 and ml_confidence >= 70:
                ml_prediction = "HOLD"
            elif price_change_pct < -2:
                ml_prediction = "NOT HOLD"
            else:
                ml_prediction = "HOLD" if ml_confidence >= 65 else "NOT HOLD"
            
            return {
                'prediction': ml_prediction,
                'confidence': ml_confidence,
                'current_price': float(current_price),
                'predicted_price': float(predicted_price),
                'price_change_pct': float(price_change_pct),
                'risk_level': risk_level,
                'recommendation': recommendation,
                'individual_predictions': prediction_result['individual_predictions'],
                'confidence_breakdown': prediction_result['confidence_breakdown'],
                'prediction_horizon': '30 days'
            }
            
        except Exception as e:
            logger.error(f"ML prediction failed: {e}")
            return None
    
    def _combine_predictions(
        self, 
        rule_based: Dict[str, Any], 
        ml_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Combine rule-based and ML predictions using weighted ensemble
        
        Strategy:
        - 60% ML weight (data-driven)
        - 40% Rule-based weight (expert knowledge from PDF)
        """
        
        # Weights
        ml_weight = 0.60
        rule_weight = 0.40
        
        # Calculate combined confidence
        combined_confidence = (
            ml_result['confidence'] * ml_weight +
            rule_based['confidence'] * rule_weight
        )
        
        # Determine if predictions agree
        predictions_agree = (rule_based['prediction'] == ml_result['prediction'])
        
        # Final prediction logic
        if predictions_agree:
            # Both agree - use agreed prediction with boosted confidence
            final_prediction = rule_based['prediction']
            confidence_boost = 1.15  # 15% boost for agreement
            final_confidence = min(int(combined_confidence * confidence_boost), 100)
            agreement_status = "✓ Models agree"
        else:
            # Disagree - use ML (higher weight) but reduce confidence
            final_prediction = ml_result['prediction']
            confidence_penalty = 0.85  # 15% reduction for disagreement
            final_confidence = int(combined_confidence * confidence_penalty)
            agreement_status = "⚠ Models disagree - using ML prediction"
        
        # Determine action color
        if final_confidence >= 75:
            action_color = "green"
        elif final_confidence >= 50:
            action_color = "yellow"
        else:
            action_color = "red"
        
        # Generate comprehensive recommendation
        recommendation = self._generate_recommendation(
            final_prediction, 
            final_confidence, 
            ml_result,
            rule_based,
            predictions_agree
        )
        
        # Combine reasons
        combined_reasons = [
            f"ML Prediction: {ml_result['prediction']} ({ml_result['confidence']}% confidence)",
            f"Rule-based: {rule_based['prediction']} ({rule_based['confidence']}% confidence)",
            agreement_status
        ] + rule_based['reasons'][:2]  # Add top 2 rule-based reasons
        
        return {
            'prediction': final_prediction,
            'confidence': final_confidence,
            'reasons': combined_reasons,
            'action_color': action_color,
            'recommendation': recommendation,
            'breakdown': {
                **rule_based['breakdown'],
                'ml_confidence': ml_result['confidence'],
                'predictions_agree': predictions_agree
            }
        }
    
    def _generate_recommendation(
        self,
        prediction: str,
        confidence: int,
        ml_result: Dict,
        rule_based: Dict,
        agree: bool
    ) -> str:
        """Generate detailed recommendation text"""
        
        if prediction == "HOLD":
            if confidence >= 80:
                strength = "Strong"
                action = "Strongly consider holding or accumulating"
            elif confidence >= 65:
                strength = "Moderate"
                action = "Consider holding position"
            else:
                strength = "Weak"
                action = "Hold with caution"
            
            base_rec = f"{strength} HOLD signal. {action}."
        else:
            if confidence >= 80:
                strength = "Strong"
                action = "Consider exiting or avoiding"
            elif confidence >= 65:
                strength = "Moderate"
                action = "Exercise caution, may want to reduce exposure"
            else:
                strength = "Weak"
                action = "Monitor closely before making decisions"
            
            base_rec = f"{strength} NOT HOLD signal. {action}."
        
        # Add agreement status
        if agree:
            base_rec += " Both ML and rule-based models agree, increasing confidence."
        else:
            base_rec += " Note: ML and traditional analysis show different signals."
        
        return base_rec
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get status of prediction models"""
        return {
            'ml_available': ML_AVAILABLE,
            'models_loaded': self.models_loaded,
            'model_type': self.model_type,
            'ensemble_predictor': self.ensemble_predictor is not None,
            'feature_engineer': self.feature_engineer is not None,
            'document_models': self.rf_model is not None,
            'prediction_methods': ['rule_based', 'ml_ensemble', 'hybrid'] if self.models_loaded else ['rule_based']
        }



