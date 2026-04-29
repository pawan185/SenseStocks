from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ============== EXISTING SCHEMAS ==============

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class UploadResponse(BaseModel):
    job_id: str
    filename: str
    status: ProcessingStatus
    message: str


class CompanyData(BaseModel):
    company: str
    ticker: str
    revenue: str
    change: str
    sentiment: str  # Bullish, Bearish, Neutral
    ai_prediction: str  # HOLD, NOT HOLD
    confidence: int


class DashboardMetrics(BaseModel):
    positive_sentiment: float
    sentiment_change: float
    documents_processed: int
    prediction_accuracy: float
    accuracy_status: str


class DashboardResponse(BaseModel):
    live_data: bool
    companies: List[CompanyData]


class AnalysisResult(BaseModel):
    job_id: str
    company_name: str
    ticker: str
    extracted_data: Dict[str, Any]
    sentiment: Dict[str, Any]
    prediction: str
    confidence: int
    timestamp: datetime


# ============== NEW ML SCHEMAS ==============

class MLPredictionInput(BaseModel):
    """Input schema for ML prediction endpoint"""
    company_symbol: str = Field(..., description="Stock ticker symbol (e.g., RELIANCE.NS)")
    historical_data: Dict[str, Any] = Field(..., description="Historical stock price data")
    fundamental_scores: Dict[str, float] = Field(default={}, description="Fundamental analysis scores")
    technical_indicators: Dict[str, float] = Field(default={}, description="Technical indicators")
    sentiment_score: float = Field(default=0.0, ge=-1.0, le=1.0, description="Sentiment score between -1 and 1")
    
    class Config:
        json_schema_extra = {
            "example": {
                "company_symbol": "RELIANCE.NS",
                "historical_data": {
                    "close": [2450.5, 2460.0, 2475.3],
                    "volume": [1000000, 1100000, 1050000]
                },
                "fundamental_scores": {
                    "revenue_growth": 0.85,
                    "profit_margin": 0.72
                },
                "technical_indicators": {
                    "rsi": 65.5,
                    "macd": 12.3
                },
                "sentiment_score": 0.75
            }
        }


class IndividualModelPredictions(BaseModel):
    """Predictions from individual ML models"""
    lstm: float = Field(..., description="LSTM model prediction")
    random_forest: float = Field(..., description="Random Forest model prediction")
    svm: float = Field(..., description="SVM model prediction")


class ConfidenceBreakdown(BaseModel):
    """Detailed confidence metrics from ML models"""
    lstm_confidence: float = Field(..., ge=0.0, le=1.0, description="LSTM model confidence")
    rf_confidence: float = Field(..., ge=0.0, le=1.0, description="Random Forest confidence")
    svm_confidence: float = Field(..., ge=0.0, le=1.0, description="SVM confidence")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Ensemble confidence score")
    model_agreement: float = Field(..., ge=0.0, le=1.0, description="Agreement between models")
    
    class Config:
        json_schema_extra = {
            "example": {
                "lstm_confidence": 0.92,
                "rf_confidence": 0.88,
                "svm_confidence": 0.85,
                "overall_confidence": 0.89,
                "model_agreement": 0.94
            }
        }


class MLPredictionOutput(BaseModel):
    """Output from ML prediction with all details"""
    company_symbol: str = Field(..., description="Stock ticker symbol")
    current_price: float = Field(..., gt=0, description="Current stock price")
    predicted_price: float = Field(..., gt=0, description="Predicted stock price")
    price_change_pct: float = Field(..., description="Expected price change percentage")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall prediction confidence")
    individual_predictions: IndividualModelPredictions
    risk_level: str = Field(..., description="Risk assessment: Low, Medium, High")
    recommendation: str = Field(..., description="Trading recommendation")
    prediction_date: str = Field(..., description="Date for prediction horizon")
    
    class Config:
        json_schema_extra = {
            "example": {
                "company_symbol": "RELIANCE.NS",
                "current_price": 2450.50,
                "predicted_price": 2580.75,
                "price_change_pct": 5.32,
                "confidence_score": 0.87,
                "individual_predictions": {
                    "lstm": 2590.20,
                    "random_forest": 2575.30,
                    "svm": 2576.75
                },
                "risk_level": "Low",
                "recommendation": "Buy",
                "prediction_date": "2025-12-15T00:00:00"
            }
        }


class PredictionResponse(BaseModel):
    """Complete ML prediction API response"""
    success: bool = Field(..., description="Whether prediction was successful")
    data: MLPredictionOutput
    confidence_breakdown: ConfidenceBreakdown
    metadata: Dict[str, Any] = Field(default={}, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "company_symbol": "RELIANCE.NS",
                    "current_price": 2450.50,
                    "predicted_price": 2580.75,
                    "price_change_pct": 5.32,
                    "confidence_score": 0.87,
                    "individual_predictions": {
                        "lstm": 2590.20,
                        "random_forest": 2575.30,
                        "svm": 2576.75
                    },
                    "risk_level": "Low",
                    "recommendation": "Buy",
                    "prediction_date": "2025-12-15T00:00:00"
                },
                "confidence_breakdown": {
                    "lstm_confidence": 0.92,
                    "rf_confidence": 0.88,
                    "svm_confidence": 0.85,
                    "overall_confidence": 0.89,
                    "model_agreement": 0.94
                },
                "metadata": {
                    "model_version": "1.0",
                    "processing_time_ms": 245
                }
            }
        }


class ModelStatus(BaseModel):
    """Status of loaded ML models"""
    models_loaded: bool = Field(..., description="Whether models are loaded")
    lstm_loaded: bool = Field(..., description="LSTM model status")
    rf_loaded: bool = Field(..., description="Random Forest model status")
    svm_loaded: bool = Field(..., description="SVM model status")
    sentiment_loaded: bool = Field(default=False, description="Sentiment model status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "models_loaded": True,
                "lstm_loaded": True,
                "rf_loaded": True,
                "svm_loaded": True,
                "sentiment_loaded": True
            }
        }


class TrainingRequest(BaseModel):
    """Request to trigger model training"""
    symbols: List[str] = Field(..., description="List of stock symbols to train on")
    start_date: str = Field(..., description="Training data start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="Training data end date (YYYY-MM-DD)")
    epochs: Optional[int] = Field(default=50, ge=1, le=200, description="Number of training epochs")
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbols": ["RELIANCE.NS", "TCS.NS", "INFY.NS"],
                "start_date": "2022-01-01",
                "end_date": "2025-01-01",
                "epochs": 50
            }
        }


class TrainingStatus(BaseModel):
    """Status of model training"""
    status: str = Field(..., description="Training status: pending, running, completed, failed")
    progress: float = Field(default=0.0, ge=0.0, le=100.0, description="Training progress percentage")
    message: str = Field(default="", description="Status message")
    models_trained: List[str] = Field(default=[], description="List of trained models")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "progress": 100.0,
                "message": "All models trained successfully",
                "models_trained": ["lstm", "random_forest", "svm", "sentiment"]
            }
        }


# ============== ERROR SCHEMAS ==============

class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(default=None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": "Model not loaded",
                "detail": "LSTM model file not found",
                "timestamp": "2025-11-15T18:00:00"
            }
        }
