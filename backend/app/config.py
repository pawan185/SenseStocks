from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    FRONTEND_URL: str = "http://localhost:8080"
    
    UPLOAD_DIR: str = "uploads"
    OUTPUT_DIR: str = "outputs"
    
    DEFAULT_MARKET: str = "NSE"
    
    class Config:
        env_file = ".env"

settings = Settings()
