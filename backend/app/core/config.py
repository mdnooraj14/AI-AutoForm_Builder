from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://autoform:autoform_pass@localhost:5432/autoform_db"
    
    # JWT
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # CORS
    allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    
    # OCR
    ocr_engine: str = "paddleocr"  # or tesseract
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # File Upload
    upload_directory: str = "./uploads"
    max_upload_size_mb: int = 50
    
    # Environment
    environment: str = "development"
    debug: bool = True
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
