"""
Application configuration management.
Supports environment-based configuration for different deployment stages.
"""
import os
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables and .env files.
    """
    # Application
    APP_NAME: str = "Calendar Event Handler"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = int(os.getenv("PORT", 8000))
    
    # Database - Neon PostgreSQL
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
    DB_ECHO: bool = DEBUG  # Log SQL queries in debug mode
    DB_POOL_SIZE: int = 5
    DB_POOL_RECYCLE: int = 3600  # Recycle connections after 1 hour
    
    # Security
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "dev-key-change-in-production-use-strong-random-key-32-chars"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30  # 30 days
    
    # Email/Notifications - SendGrid
    SENDGRID_API_KEY: Optional[str] = os.getenv("SENDGRID_API_KEY")
    SENDGRID_FROM_EMAIL: str = os.getenv("SENDGRID_FROM_EMAIL", "noreply@calendareventhandler.com")
    
    # APScheduler Configuration
    SCHEDULER_ENABLED: bool = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
    SCHEDULER_TIMEZONE: str = "UTC"  # Will be user-configurable later
    REMINDER_CHECK_INTERVAL: int = int(os.getenv("REMINDER_CHECK_INTERVAL", 5))  # minutes
    
    # Default reminders (in minutes before event)
    DEFAULT_SPORT_REMINDERS: list[int] = [2880, 30]  # 2 days, 30 minutes
    DEFAULT_CUSTOM_REMINDERS: list[int] = [1440]     # 1 day
    
    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        os.getenv("FRONTEND_URL", "http://localhost:3000"),
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def database_url_async(self) -> str:
        """Convert sync database URL to async format for SQLAlchemy."""
        if not self.DATABASE_URL:
            raise ValueError("DATABASE_URL not set")
        # Convert postgresql:// to postgresql+asyncpg:// for async driver
        if self.DATABASE_URL.startswith("postgresql://"):
            return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
        return self.DATABASE_URL
    
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.ENVIRONMENT.lower() == "production"
    
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.ENVIRONMENT.lower() == "development"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses @lru_cache for performance.
    """
    return Settings()
