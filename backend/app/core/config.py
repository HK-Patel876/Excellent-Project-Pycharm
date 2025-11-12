# config.py - Improved version
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI Trading System"

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./trading.db")

    # Trading APIs (with better error handling)
    ALPACA_API_KEY: str = os.getenv("ALPACA_API_KEY", "demo_key")
    ALPACA_SECRET_KEY: str = os.getenv("ALPACA_SECRET_KEY", "demo_secret")
    ALPACA_BASE_URL: str = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")

    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    class Config:
        case_sensitive = True


settings = Settings()