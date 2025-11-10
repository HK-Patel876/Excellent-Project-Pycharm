from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
import pandas as pd
from app.services.data_service import DataService
from app.db.database import get_db
from app.models.data_models import MarketDataRequest, OHLCV, TechnicalIndicators

router = APIRouter()

@router.get("/historical/{symbol}")
async def get_historical_data(
    symbol: str,
    timeframe: str = "1D",
    limit: int = 1000,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    data_service: DataService = Depends(DataService)
):
    """Get historical market data for a symbol"""
    try:
        data = await data_service.get_historical_data(
            symbol, timeframe, limit, start_date, end_date
        )
        
        if data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for symbol {symbol}")
        
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "data": data.to_dict('records'),
            "count": len(data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/realtime/{symbol}")
async def get_real_time_data(
    symbol: str,
    data_service: DataService = Depends(DataService)
):
    """Get real-time market data"""
    try:
        data = await data_service.get_real_time_data(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/symbols")
async def get_available_symbols():
    """Get list of available trading symbols"""
    return {
        "stocks": ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", "META", "NFLX", "NVDA"],
        "crypto": ["BTC/USDT", "ETH/USDT", "ADA/USDT", "DOT/USDT", "SOL/USDT"]
    }

@router.post("/bulk")
async def get_bulk_data(
    request: MarketDataRequest,
    data_service: DataService = Depends(DataService)
):
    """Get bulk market data for multiple symbols"""
    try:
        results = {}
        for symbol in request.symbols:
            data = await data_service.get_historical_data(
                symbol, request.timeframe, request.limit, request.start_date, request.end_date
            )
            results[symbol] = data.to_dict('records') if not data.empty else []
        
        return {
            "timeframe": request.timeframe,
            "data": results,
            "total_symbols": len(request.symbols)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))