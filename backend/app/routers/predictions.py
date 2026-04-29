from fastapi import APIRouter
from typing import List, Dict

router = APIRouter()

@router.get("/recent")
async def get_recent_predictions():
    """Get recent AI predictions"""
    return {
        "predictions": [
            {
                "company": "IB Infotech Enterprises Limited",
                "prediction": "NOT HOLD",
                "confidence": 60,
                "date": "2025-10-29"
            }
        ]
    }

@router.get("/accuracy")
async def get_prediction_accuracy():
    """Prediction accuracy metrics"""
    return {
        "overall_accuracy": 89.0,
        "last_30_days": 91.5,
        "total_predictions": 1247,
        "correct_predictions": 1110
    }
