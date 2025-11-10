from typing import Callable
from fastapi import FastAPI
from app.db.database import engine
from app.db.database import Base

def create_start_app_handler(app: FastAPI) -> Callable:
    async def start_app() -> None:
        # Create database tables
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    return start_app

def create_stop_app_handler(app: FastAPI) -> Callable:
    async def stop_app() -> None:
        # Cleanup tasks
        print("Shutting down AI Trading System...")
    return stop_app