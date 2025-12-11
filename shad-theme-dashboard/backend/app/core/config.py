from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "RMG ERP System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"

    # PostgreSQL Database
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "root"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "rmg_erp"

    DATABASE_URL: Optional[str] = None

    # JWT Settings
    SECRET_KEY: str = "your-secret-key-change-this-in-production-please-make-it-secure"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # Redis Cache
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # CORS - Allow access from local network
    # Note: FastAPI doesn't support CIDR notation, so we allow all origins in development
    # For production, specify exact origins
    # Server IP can be set via SERVER_IP environment variable
    SERVER_IP: Optional[str] = None
    
    def get_cors_origins(self) -> list:
        """Dynamically build CORS origins list"""
        origins = [
            "http://localhost:3000",
            "http://localhost:2222",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:2222",
        ]
        
        # Add server IP if provided
        if self.SERVER_IP:
            origins.extend([
                f"http://{self.SERVER_IP}:2222",
                f"http://{self.SERVER_IP}:3000",
            ])
        
        # Parse additional origins from environment variable if provided
        import os
        additional_origins = os.getenv("ADDITIONAL_CORS_ORIGINS", "")
        if additional_origins:
            origins.extend([origin.strip() for origin in additional_origins.split(",") if origin.strip()])
        
        return origins
    
    BACKEND_CORS_ORIGINS: list = []  # Will be populated dynamically

    class Config:
        case_sensitive = True
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.DATABASE_URL:
            self.DATABASE_URL = f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        # Populate CORS origins dynamically
        self.BACKEND_CORS_ORIGINS = self.get_cors_origins()


settings = Settings()
