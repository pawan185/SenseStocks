import asyncio
from app.services.nlp_service import NLPService

async def test_financial_extraction():
    nlp_service = NLPService()
    
    sample_text = """
    Apple Inc. (AAPL) Financial Report Q4 2024
    
    Total Revenue: $394.3B
    Net Income: $95.2B
    EPS: $6.45
    Market Cap: $2.8T
    
    The company showed strong growth with a 12.5% increase in revenue
    compared to the previous year. The outlook remains positive with
    continued expansion in services and wearables segments.
    """
    
    result = await nlp_service.extract_financial_data(sample_text)
    
    print("Extraction Results:")
    print(f"Company: {result['company_name']}")
    print(f"Ticker: {result['ticker_symbol']}")
    print(f"Revenue: {result['revenue']}")
    print(f"Sentiment: {result['sentiment']}")
    print(f"Financial Metrics: {result['financial_metrics']}")

if __name__ == "__main__":
    asyncio.run(test_financial_extraction())
