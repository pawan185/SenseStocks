from fastapi import APIRouter
from typing import List, Dict, Any

router = APIRouter()

@router.get("/overview")
async def get_analytics_overview():
    """Analytics overview page data"""
    return {
        "total_documents": 1247,
        "companies_analyzed": 156,
        "average_sentiment": 73.0,
        "prediction_accuracy": 89.0,
        "top_performing_sectors": [
            {"sector": "Technology", "growth": "+15.2%"},
            {"sector": "Banking", "growth": "+12.8%"},
            {"sector": "Pharma", "growth": "+9.5%"}
        ]
    }

@router.get("/trends")
async def get_trends():
    """Sentiment trends over time"""
    return {
        "labels": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "bullish": [65, 68, 70, 73, 75, 73, 76],
        "bearish": [20, 18, 17, 15, 14, 15, 12],
        "neutral": [15, 14, 13, 12, 11, 12, 12]
    }
