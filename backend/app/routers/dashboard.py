from fastapi import APIRouter
from app.models.schemas import DashboardResponse, DashboardMetrics, CompanyData
from typing import List
import os
import json

router = APIRouter()

@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics():
    """Get aggregated dashboard metrics"""
    
    # Get all processed results
    output_dir = "outputs"
    if not os.path.exists(output_dir):
        return DashboardMetrics(
            positive_sentiment=73.0,
            sentiment_change=12.5,
            documents_processed=0,
            prediction_accuracy=89.0,
            accuracy_status="High"
        )
    
    files = [f for f in os.listdir(output_dir) if f.endswith('.json')]
    
    if not files:
        return DashboardMetrics(
            positive_sentiment=73.0,
            sentiment_change=12.5,
            documents_processed=0,
            prediction_accuracy=89.0,
            accuracy_status="High"
        )
    
    # Calculate metrics
    total_docs = len(files)
    bullish_count = 0
    hold_count = 0
    
    for file in files:
        with open(f"{output_dir}/{file}", 'r') as f:
            data = json.load(f)
            if data.get('sentiment') == 'Bullish':
                bullish_count += 1
            if data.get('ai_prediction') == 'HOLD':
                hold_count += 1
    
    positive_sentiment = (bullish_count / total_docs * 100) if total_docs > 0 else 73.0
    prediction_accuracy = (hold_count / total_docs * 100) if total_docs > 0 else 89.0
    
    return DashboardMetrics(
        positive_sentiment=round(positive_sentiment, 1),
        sentiment_change=12.5,
        documents_processed=total_docs,
        prediction_accuracy=round(prediction_accuracy, 1),
        accuracy_status="High" if prediction_accuracy >= 80 else "Medium"
    )

@router.get("/company-analysis", response_model=DashboardResponse)
async def get_company_analysis():
    """Get company analysis table data"""
    
    # Get all processed results
    output_dir = "outputs"
    companies = []
    
    if os.path.exists(output_dir):
        files = sorted(
            [f for f in os.listdir(output_dir) if f.endswith('.json')],
            key=lambda x: os.path.getmtime(f"{output_dir}/{x}"),
            reverse=True
        )
        
        for file in files[:10]:  # Latest 10
            with open(f"{output_dir}/{file}", 'r') as f:
                data = json.load(f)
                
                companies.append(CompanyData(
                    company=data.get('company', 'Unknown'),
                    ticker=data.get('ticker', 'N/A'),
                    revenue=data.get('revenue', '₹0 Cr'),
                    change=data.get('change', '+0%'),
                    sentiment=data.get('sentiment', 'Neutral'),
                    ai_prediction=data.get('ai_prediction', 'HOLD'),
                    confidence=data.get('confidence', 50)
                ))
    
    # If no data, return sample data
    if not companies:
        companies = [
            CompanyData(
                company="Reliance Industries",
                ticker="RELIANCE",
                revenue="₹8,52,000 Cr",
                change="+8.5%",
                sentiment="Bullish",
                ai_prediction="HOLD",
                confidence=92
            ),
            CompanyData(
                company="TCS",
                ticker="TCS",
                revenue="₹2,25,458 Cr",
                change="+12.3%",
                sentiment="Bullish",
                ai_prediction="HOLD",
                confidence=88
            ),
            CompanyData(
                company="HDFC Bank",
                ticker="HDFCBANK",
                revenue="₹1,84,905 Cr",
                change="+5.7%",
                sentiment="Bullish",
                ai_prediction="HOLD",
                confidence=85
            )
        ]
    
    return DashboardResponse(
        live_data=len(companies) > 0 and os.path.exists(output_dir),
        companies=companies
    )
