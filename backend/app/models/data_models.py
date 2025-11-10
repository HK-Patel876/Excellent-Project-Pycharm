from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class OHLCV(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    symbol: str

class TechnicalIndicators(BaseModel):
    timestamp: datetime
    symbol: str
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_hist: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    ema_12: Optional[float] = None
    ema_26: Optional[float] = None
    atr: Optional[float] = None
    volatility: Optional[float] = None

class MarketDataRequest(BaseModel):
    symbols: List[str]
    timeframe: str = "1D"
    limit: int = 1000
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class RealTimeData(BaseModel):
    symbol: str
    price: float
    volume: float
    timestamp: datetime
    bid: float
    ask: float
    spread: float