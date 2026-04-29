from fastapi import APIRouter, HTTPException
from app.services.predictor import Predictor
from app.models.schemas import MLPredictionInput, PredictionResponse
from typing import Dict

router = APIRouter()
predictor = Predictor()

@router.post("/predict", response_model=PredictionResponse)
async def predict_stock_price(input_data: MLPredictionInput):
    """Get ML-based stock price prediction"""
    
    try:
        # Get prediction
        result = predictor._get_ml_prediction({
            'symbol': input_data.company_symbol,
            'historical_data': input_data.historical_data,
            'fundamental_scores': input_data.fundamental_scores,
            'technical_indicators': input_data.technical_indicators,
            'sentiment_score': input_data.sentiment_score
        })
        
        if 'error' in result:
            raise HTTPException(status_code=500, detail=result['error'])
        
        return PredictionResponse(
            success=True,
            data=result,
            confidence_breakdown=result['confidence_breakdown'],
            metadata={
                'model_version': '1.0',
                'timestamp': result['prediction_date']
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/model-status")
async def get_model_status():
    """Check if ML models are loaded"""
    predictor.load_ml_models()
    
    return {
        'models_loaded': predictor.models_loaded,
        'lstm_loaded': predictor.ensemble.lstm_model is not None,
        'rf_loaded': predictor.ensemble.rf_model is not None,
        'svm_loaded': predictor.ensemble.svm_model is not None
    }
