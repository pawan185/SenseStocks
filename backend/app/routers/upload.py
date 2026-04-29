from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.models.schemas import UploadResponse, ProcessingStatus
from typing import List
import uuid
import os
import json
from datetime import datetime
from app.services.data_aggregator import DataAggregator

# CREATE ROUTER
router = APIRouter()

# Store for processed results
processed_results = {}
pending_batch_jobs = {}  # Track batch uploads

@router.post("/", response_model=UploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Upload single financial document"""
    try:
        job_id = str(uuid.uuid4())
        
        # Save file
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_extension = file.filename.split('.')[-1].lower()
        file_path = f"{upload_dir}/{job_id}.{file_extension}"
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Start processing
        background_tasks.add_task(process_document, job_id, file_path, file.filename)
        
        return UploadResponse(
            job_id=job_id,
            filename=file.filename,
            status=ProcessingStatus.PENDING,
            message=f"✅ Uploaded: {file.filename}"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch")
async def upload_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Upload multiple files for the same company (PDF + Image + Web link)
    All sources will be analyzed and merged into ONE comprehensive report
    """
    try:
        batch_id = str(uuid.uuid4())
        job_ids = []
        
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        print(f"\n📦 BATCH UPLOAD STARTED: {batch_id}")
        print(f"   Received {len(files)} files")
        
        # Save all files
        for file in files:
            job_id = str(uuid.uuid4())
            job_ids.append(job_id)
            
            file_extension = file.filename.split('.')[-1].lower()
            file_path = f"{upload_dir}/{job_id}.{file_extension}"
            
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            print(f"   ✅ Saved: {file.filename}")
            
            # Store file info for batch processing
            pending_batch_jobs[job_id] = {
                'file_path': file_path,
                'filename': file.filename,
                'batch_id': batch_id
            }
        
        # Process all files and merge results in background
        background_tasks.add_task(process_batch_and_merge, batch_id, job_ids)
        
        return {
            "batch_id": batch_id,
            "job_ids": job_ids,
            "files_count": len(files),
            "message": f"✅ Processing {len(files)} files for the same company. Results will be merged."
        }
        
    except Exception as e:
        print(f"❌ Batch upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

async def process_document(job_id: str, file_path: str, filename: str):
    """Process single document"""
    try:
        # Import services here to avoid circular imports
        from app.services.document_parser import DocumentParser
        from app.services.data_extractor import FinancialDataExtractor
        from app.services.sentiment_analyzer import SentimentAnalyzer
        from app.services.predictor import StockPredictor
        from app.services.fundamental_analyzer import FundamentalAnalyzer
        from app.services.technical_analyzer import TechnicalAnalyzer
        
        print(f"\n🔄 Processing: {filename}")
        
        # Initialize services
        doc_parser = DocumentParser()
        data_extractor = FinancialDataExtractor()
        sentiment_analyzer = SentimentAnalyzer()
        fundamental_analyzer = FundamentalAnalyzer()
        technical_analyzer = TechnicalAnalyzer()
        predictor = StockPredictor()
        
        # Step 1: Parse
        print("📄 Parsing...")
        parsed_data = await doc_parser.parse_document(file_path)
        text = parsed_data.get('text', '')
        print(f"✅ Extracted {len(text)} chars")
        
        # Step 2: Extract
        print("💰 Extracting data...")
        extracted_data = data_extractor.extract_all(text)
        print(f"✅ Company: {extracted_data['company']}")
        print(f"✅ Revenue: {extracted_data['revenue']['formatted']}")
        print(f"✅ Profit: {extracted_data['profit']['formatted']}")
        
        # Step 3: Fundamental
        print("📊 Fundamental analysis...")
        fundamental = fundamental_analyzer.analyze(extracted_data)
        print(f"✅ Score: {fundamental['health_score']}/100")
        
        # Step 4: Technical
        print("📈 Technical analysis...")
        technical = technical_analyzer.analyze(extracted_data, text)
        print(f"✅ Signal: {technical['technical_signal']}")
        
        # Step 5: Sentiment
        print("😊 Sentiment...")
        sentiment = sentiment_analyzer.analyze(text)
        print(f"✅ Sentiment: {sentiment['sentiment']}")
        
        # Step 6: Prediction
        print("🤖 Predicting...")
        prediction = predictor.predict(extracted_data, sentiment, fundamental, technical)
        print(f"✅ Prediction: {prediction['prediction']}")
        
        # Save result
        result = {
            'job_id': job_id,
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'company': extracted_data['company'],
            'ticker': extracted_data['ticker'],
            'revenue': extracted_data['revenue']['formatted'],
            'change': extracted_data['growth'],
            'sentiment': sentiment['sentiment'],
            'ai_prediction': prediction['prediction'],
            'confidence': prediction['confidence'],
            'extracted_data': extracted_data,
            'fundamental_analysis': fundamental,
            'technical_analysis': technical,
            'sentiment_analysis': sentiment,
            'prediction_details': prediction
        }
        
        os.makedirs("outputs", exist_ok=True)
        with open(f"outputs/{job_id}.json", 'w') as f:
            json.dump(result, f, indent=2)
        
        processed_results[job_id] = result
        print(f"✅ Complete!\n")
        
        return result
        
    except Exception as e:
        print(f"❌ Error processing {filename}: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

async def process_batch_and_merge(batch_id: str, job_ids: List[str]):
    """
    Process multiple files and merge them into ONE comprehensive analysis
    """
    try:
        print(f"\n🔄 BATCH PROCESSING: {batch_id}")
        print(f"   Processing {len(job_ids)} files for the same company...")
        
        all_results = []
        
        # Process each file individually
        for job_id in job_ids:
            if job_id in pending_batch_jobs:
                file_info = pending_batch_jobs[job_id]
                print(f"   Processing: {file_info['filename']}")
                result = await process_document(
                    job_id,
                    file_info['file_path'],
                    file_info['filename']
                )
                if result:
                    all_results.append(result)
                    print(f"   ✅ Completed: {file_info['filename']}")
                else:
                    print(f"   ❌ Failed: {file_info['filename']}")
        
        if not all_results:
            print("❌ No valid results to merge")
            return
        
        # Aggregate results using DataAggregator
        print(f"\n🔀 MERGING DATA from {len(all_results)} sources...")
        aggregator = DataAggregator()
        merged_result = aggregator.aggregate_multiple_sources(all_results)
        
        # IMPORTANT: Save with proper ID format that frontend expects
        # Frontend uses: merged_{batch_id}
        merged_job_id = f"merged_{batch_id}"
        output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = f"{output_dir}/{merged_job_id}.json"
        with open(output_path, 'w') as f:
            json.dump(merged_result, f, indent=2)
        
        # Store in memory
        processed_results[merged_job_id] = merged_result
        
        print(f"\n✅ BATCH COMPLETE!")
        print(f"   Company: {merged_result.get('company')}")
        print(f"   Sources Combined: {merged_result.get('sources')}")
        print(f"   Merged Job ID: {merged_job_id}")
        print(f"   Saved to: {output_path}")
        print(f"   Confidence: {merged_result.get('confidence')}%")
        print(f"   Recommendation: {merged_result.get('ai_prediction')}\n")
        
        # Clean up batch tracking
        for job_id in job_ids:
            if job_id in pending_batch_jobs:
                del pending_batch_jobs[job_id]
        
    except Exception as e:
        print(f"❌ Batch merge error: {str(e)}")
        import traceback
        traceback.print_exc()

@router.get("/status/{job_id}")
async def get_status(job_id: str):
    """Get processing status"""
    
    # Check in-memory first
    if job_id in processed_results:
        return {
            "status": "completed",
            "result": processed_results[job_id],
            "type": "merged" if job_id.startswith('merged_') else "single"
        }
    
    # Check file system
    output_file = f"outputs/{job_id}.json"
    if os.path.exists(output_file):
        with open(output_file, 'r') as f:
            result = json.load(f)
        processed_results[job_id] = result  # Cache it
        return {
            "status": "completed",
            "result": result,
            "type": "merged" if job_id.startswith('merged_') else "single"
        }
    
    # Still processing
    return {"status": "processing"}

@router.get("/batch/status/{batch_id}")
async def get_batch_status(batch_id: str):
    """Get batch processing status"""
    
    merged_job_id = f"merged_{batch_id}"
    
    # Check in-memory
    if merged_job_id in processed_results:
        return {
            "status": "completed",
            "batch_id": batch_id,
            "merged_job_id": merged_job_id,
            "result": processed_results[merged_job_id]
        }
    
    # Check file system
    output_file = f"outputs/{merged_job_id}.json"
    if os.path.exists(output_file):
        with open(output_file, 'r') as f:
            result = json.load(f)
        processed_results[merged_job_id] = result  # Cache it
        return {
            "status": "completed",
            "batch_id": batch_id,
            "merged_job_id": merged_job_id,
            "result": result
        }
    
    # Still processing
    return {
        "status": "processing",
        "batch_id": batch_id,
        "message": "Analyzing and merging data from multiple sources..."
    }

@router.get("/debug/outputs")
async def debug_outputs():
    """Debug endpoint to check what files exist"""
    output_dir = "outputs"
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        return {
            "output_files": files,
            "processed_results_keys": list(processed_results.keys()),
            "pending_batch_jobs": list(pending_batch_jobs.keys())
        }
    return {
        "output_files": [],
        "processed_results_keys": list(processed_results.keys()),
        "message": "No outputs directory"
    }

@router.post("/test-with-data")
async def test_with_manual_data():
    """Test endpoint with manual data to verify Excel generation works correctly"""
    
    test_data = {
        'job_id': 'test_123',
        'filename': 'test_pnb.pdf',
        'timestamp': datetime.now().isoformat(),
        'company': 'PNB National Stock Exchange of India Limited',
        'ticker': 'BSE:532461',
        'revenue': '₹ 346.76 Cr',
        'change': '+1257.90%',
        'sentiment': 'Neutral',
        'ai_prediction': 'HOLD',
        'confidence': 56,
        'extracted_data': {
            'company': 'PNB National Stock Exchange of India Limited',
            'ticker': 'BSE:532461',
            'revenue': {
                'value': 346.76,  # THIS IS THE KEY - Real revenue value
                'unit': 'Cr',
                'formatted': '₹ 346.76 Cr'
            },
            'profit': {
                'value': 30.00,  # THIS IS THE KEY - Real profit value
                'unit': 'Cr',
                'formatted': '₹ 30.00 Cr'
            },
            'growth': '+1257.90%',
            'financials': {}
        },
        'fundamental_analysis': {
            'health_score': 40,
            'investment_grade': 'C',
            'risk_level': 'High',
            'profit_margin': 8.65,  # THIS IS THE KEY - Real profit margin
            'revenue_quality': 'Mid-Cap',
            'growth_quality': 'High',
            'growth_trend': 'Upward',
            'financial_health': 'Moderate'
        },
        'technical_analysis': {
            'technical_score': 100,
            'technical_signal': 'Strong Buy',
            'price_trend': 'Bullish',
            'trend_strength': 'Strong',
            'momentum': 85,
            'momentum_signal': 'Positive',
            'chart_pattern': 'Ascending Triangle',
            'short_term_trend': 'Bullish',
            'long_term_trend': 'Bullish'
        },
        'sentiment_analysis': {
            'sentiment': 'Neutral',
            'confidence': 50
        },
        'prediction_details': {
            'prediction': 'HOLD',
            'confidence': 56,
            'recommendation': 'Moderate opportunity - High growth but needs caution',
            'reasons': [
                'Exceptional growth rate of +1257.90%',
                'Strong technical indicators showing bullish momentum',
                'Moderate fundamental health needs improvement'
            ],
            'breakdown': {
                'fundamental_score': 40,
                'technical_score': 100,
                'sentiment_score': 50,
                'overall_grade': 'C'
            }
        }
    }
    
    # Save test data
    os.makedirs("outputs", exist_ok=True)
    with open(f"outputs/test_123.json", 'w') as f:
        json.dump(test_data, f, indent=2)
    
    # Also store in memory
    processed_results['test_123'] = test_data
    
    return {
        "status": "success",
        "job_id": "test_123",
        "message": "✅ Test data created successfully!",
        "instructions": [
            "1. Download Excel: http://localhost:8000/api/export/test_123/excel",
            "2. Check Financial Metrics sheet - Row 18 should have revenue values",
            "3. Check Quarterly Comparison sheet - Row 2 should have revenue and profit margin",
            "4. Verify Q3 FY25 is highlighted as current quarter (gold background)",
            "5. Confirm Q4 FY25 column is empty"
        ],
        "data": {
            "company": test_data['company'],
            "revenue": test_data['revenue'],
            "profit_margin": f"{test_data['fundamental_analysis']['profit_margin']}%",
            "growth": test_data['change']
        }
    }

@router.get("/debug/extraction/{job_id}")
async def debug_extraction(job_id: str):
    """Debug endpoint to see what was extracted from a specific job"""
    
    output_file = f"outputs/{job_id}.json"
    if os.path.exists(output_file):
        with open(output_file, 'r') as f:
            result = json.load(f)
        
        return {
            "job_id": job_id,
            "company": result.get('company'),
            "extracted_data": result.get('extracted_data'),
            "revenue": result.get('extracted_data', {}).get('revenue'),
            "profit": result.get('extracted_data', {}).get('profit'),
            "profit_margin": result.get('fundamental_analysis', {}).get('profit_margin'),
            "message": "Check if revenue/profit values are non-zero"
        }
    
    return {"error": "Job not found", "job_id": job_id}
