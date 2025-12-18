"""
Application configuration
Environment variables and settings
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Testing System with Proctoring"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/testing_system"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"  # CHANGE THIS!
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # MinIO / S3 Storage
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "proctoring-videos"
    MINIO_SECURE: bool = False
    
    # File Upload
    MAX_FILE_SIZE_MB: int = 100
    ALLOWED_IMAGE_EXTENSIONS: set[str] = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    
    # Proctoring
    VIDEO_CHUNK_DURATION_SECONDS: int = 30
    PROCTORING_RETENTION_DAYS: int = 30
    
    # iolo Integration (optional)
    IOLO_API_KEY: Optional[str] = None
    IOLO_API_URL: Optional[str] = None
    IOLO_ENABLED: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
