import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.prediction_service import PredictionService

def test_predictions():
    prediction_service = PredictionService()
    
    # Test Case 1: Strong Buy Signal
    strong_buy_data = {
        "company_name": "Apple Inc.",
        "ticker_symbol": "AAPL",
        "revenue": {"value": 394.3, "unit": "B"},
        "sentiment": {"sentiment": "Bullish", "confidence": 95},
        "financial_metrics": {
            "profit_margin": 25.0,
            "eps": 6.45
        },
        "change_percentage": 12.5
    }
    
    result = prediction_service.predict_stock_action(strong_buy_data)
    print("\n=== Strong Buy Test ===")
    print(f"Prediction: {result['prediction']}")
    print(f"Confidence: {result['confidence']}%")
    print(f"Reason: {result['reason']}")
    
    # Test Case 2: Hold Signal
    hold_data = {
        "company_name": "Microsoft Corp.",
        "revenue": {"value": 211.9, "unit": "B"},
        "sentiment": {"sentiment": "Neutral", "confidence": 85},
        "financial_metrics": {"profit_margin": 20.0},
        "change_percentage": 3.8
    }
    
    result = prediction_service.predict_stock_action(hold_data)
    print("\n=== Hold Test ===")
    print(f"Prediction: {result['prediction']}")
    print(f"Confidence: {result['confidence']}%")
    print(f"Reason: {result['reason']}")
    
    # Test Case 3: Not Hold Signal
    bearish_data = {
        "company_name": "Tesla Inc.",
        "revenue": {"value": 96.8, "unit": "B"},
        "sentiment": {"sentiment": "Bearish", "confidence": 78},
        "financial_metrics": {"profit_margin": 10.0},
        "change_percentage": -2.1
    }
    
    result = prediction_service.predict_stock_action(bearish_data)
    print("\n=== Bearish Test ===")
    print(f"Prediction: {result['prediction']}")
    print(f"Confidence: {result['confidence']}%")
    print(f"Reason: {result['reason']}")

if __name__ == "__main__":
    test_predictions()
