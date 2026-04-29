import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add backend directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create necessary directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("app/ml_models", exist_ok=True)
os.makedirs("training_data", exist_ok=True)

# Application state for ML models
app_state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    Loads ML models on startup and cleans up on shutdown
    """
    # ============== STARTUP ==============
    logger.info("🚀 Starting SenseStocks API v2.0...")
    
    # Load ML models at startup
    try:
        from app.services.predictor import StockPredictor
        
        logger.info("📊 Loading ML prediction models...")
        predictor = StockPredictor()
        
        # Store in app state
        app_state['predictor'] = predictor
        app_state['models_loaded'] = predictor.models_loaded
        
        if predictor.models_loaded:
            logger.info("✅ ML models loaded successfully!")
        else:
            logger.warning("⚠️ ML models not found. Using rule-based prediction only.")
            logger.info("💡 Tip: Run 'python -m app.training.train_models' to train ML models.")
        
    except Exception as e:
        logger.error(f"❌ Error loading ML models: {e}")
        app_state['predictor'] = None
        app_state['models_loaded'] = False
    
    # Load sentiment analyzer
    try:
        from app.services.sentiment_analyzer import SentimentAnalyzer
        
        logger.info("🎭 Initializing sentiment analyzer...")
        sentiment_analyzer = SentimentAnalyzer()
        app_state['sentiment_analyzer'] = sentiment_analyzer
        logger.info("✅ Sentiment analyzer ready!")
        
    except Exception as e:
        logger.error(f"❌ Error loading sentiment analyzer: {e}")
        app_state['sentiment_analyzer'] = None
    
    logger.info("✅ Application startup complete!")
    
    yield  # Application is running
    
    # ============== SHUTDOWN ==============
    logger.info("👋 Shutting down SenseStocks API...")
    
    # Cleanup if needed
    app_state.clear()
    logger.info("✅ Cleanup complete!")


# Initialize FastAPI with lifespan
app = FastAPI(
    title="SenseStocks API",
    description="AI-powered financial document analysis with ML predictions",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== ROOT ENDPOINTS ==============

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "SenseStocks API v2.0",
        "status": "running",
        "features": [
            "Document Analysis",
            "ML Price Prediction",
            "Sentiment Analysis",
            "Technical Analysis",
            "Fundamental Analysis"
        ],
        "ml_models_loaded": app_state.get('models_loaded', False)
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "SenseStocks Backend",
        "version": "2.0.0",
        "ml_status": "loaded" if app_state.get('models_loaded') else "not_loaded",
        "sentiment_analyzer": "loaded" if app_state.get('sentiment_analyzer') else "not_loaded"
    }


@app.get("/api/status")
async def get_status():
    """Get detailed system status"""
    predictor = app_state.get('predictor')
    
    model_status = {}
    if predictor:
        model_status = predictor.get_model_status()
    
    return {
        "api_version": "2.0.0",
        "models": model_status,
        "services": {
            "predictor": predictor is not None,
            "sentiment_analyzer": app_state.get('sentiment_analyzer') is not None
        },
        "directories": {
            "uploads": os.path.exists("uploads"),
            "outputs": os.path.exists("outputs"),
            "ml_models": os.path.exists("app/ml_models")
        }
    }


# ============== LOAD ROUTERS ==============
loaded_routers = []

# Upload router
try:
    from app.routers import upload
    app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
    loaded_routers.append("upload")
    logger.info("✓ Loaded upload router")
except Exception as e:
    logger.error(f"⚠️ Could not load upload router: {e}")

# Dashboard router
try:
    from app.routers import dashboard
    app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])
    loaded_routers.append("dashboard")
    logger.info("✓ Loaded dashboard router")
except Exception as e:
    logger.error(f"⚠️ Could not load dashboard router: {e}")

# Analytics router
try:
    from app.routers import analytics
    app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
    loaded_routers.append("analytics")
    logger.info("✓ Loaded analytics router")
except Exception as e:
    logger.error(f"⚠️ Could not load analytics router: {e}")

# Predictions router
try:
    from app.routers import predictions
    app.include_router(predictions.router, prefix="/api/predictions", tags=["Predictions"])
    loaded_routers.append("predictions")
    logger.info("✓ Loaded predictions router")
except Exception as e:
    logger.error(f"⚠️ Could not load predictions router: {e}")

# Export router
try:
    from app.routers import export as export_router
    app.include_router(export_router.router, prefix="/api/export", tags=["Export"])
    loaded_routers.append("export")
    logger.info("✓ Loaded export router")
except Exception as e:
    logger.error(f"⚠️ Could not load export router: {e}")

# ML Prediction router (NEW)
try:
    from app.routers import ml_predict
    app.include_router(ml_predict.router, prefix="/api/ml", tags=["ML Prediction"])
    loaded_routers.append("ml_predict")
    logger.info("✓ Loaded ML prediction router")
except Exception as e:
    logger.warning(f"⚠️ Could not load ML prediction router: {e}")
    logger.info("💡 This is expected if ML modules are not yet created")


logger.info(f"✅ Loaded routers: {', '.join(loaded_routers)}")


# ============== DEPENDENCY INJECTION ==============

def get_predictor():
    """Dependency to get the predictor instance"""
    predictor = app_state.get('predictor')
    if predictor is None:
        from app.services.predictor import StockPredictor
        predictor = StockPredictor()
        app_state['predictor'] = predictor
    return predictor


def get_sentiment_analyzer():
    """Dependency to get the sentiment analyzer instance"""
    analyzer = app_state.get('sentiment_analyzer')
    if analyzer is None:
        from app.services.sentiment_analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        app_state['sentiment_analyzer'] = analyzer
    return analyzer


# Make dependencies available to routers
app.state.get_predictor = get_predictor
app.state.get_sentiment_analyzer = get_sentiment_analyzer


# ============== ERROR HANDLERS ==============

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return {
        "error": "Not Found",
        "message": f"The endpoint {request.url.path} does not exist",
        "docs": "/docs"
    }


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    logger.error(f"Internal error: {exc}")
    return {
        "error": "Internal Server Error",
        "message": "An unexpected error occurred",
        "tip": "Check logs for details"
    }


# ============== RUN APPLICATION ==============

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting uvicorn server...")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
