from fastapi import Depends, HTTPException, status
from app.db.database import get_db
from app.services.data_service import DataService
from app.services.trading_service import TradingService
from app.services.ai_service import AIService
from app.services.risk_service import RiskService
from app.db.repos.data_repo import DataRepo
from app.db.repos.trading_repo import TradingRepo

def get_data_service(db = Depends(get_db)) -> DataService:
    return DataService()

def get_trading_service(db = Depends(get_db)) -> TradingService:
    return TradingService()

def get_ai_service() -> AIService:
    return AIService()

def get_risk_service() -> RiskService:
    return RiskService()

def get_data_repo(db = Depends(get_db)) -> DataRepo:
    return DataRepo(db)

def get_trading_repo(db = Depends(get_db)) -> TradingRepo:
    return TradingRepo(db)