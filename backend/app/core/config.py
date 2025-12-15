import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Oracle ERP Screenshot Intelligence"
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str = "sqlite:///./sql_app.db"
    
    AI_API_KEY: str = "sk-placeholder"
    AI_BASE_URL: str = "http://localhost:11434/v1"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    VISION_MODEL: str = "llama3:8b"
    AI_USE_VISION: bool = False
    AI_USE_LOCAL_OCR: bool = True
    AI_TIMEOUT: float = 300.0
    
    UPLOAD_DIR: str = "uploads"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
