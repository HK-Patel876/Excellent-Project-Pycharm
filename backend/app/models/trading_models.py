from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"

class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"

class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class TradingDecision(BaseModel):
    symbol: str
    action: str  # BUY, SELL, HOLD
    confidence: float
    reason: str
    timestamp: datetime = None
    suggested_quantity: Optional[float] = None
    suggested_price: Optional[float] = None

    @validator('confidence')
    def confidence_range(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Confidence must be between 0 and 1')
        return v

    def __init__(self, **data):
        if 'timestamp' not in data:
            data['timestamp'] = datetime.utcnow()
        super().__init__(**data)

class MarketState(BaseModel):
    symbol: str
    timestamp: datetime
    price: float
    volume: float
    indicators: Dict[str, Any]
    sentiment: Optional[float] = None
    volatility: Optional[float] = None

class OrderRequest(BaseModel):
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: str = "gtc"

class Position(BaseModel):
    symbol: str
    quantity: float
    entry_price: float
    current_price: float
    unrealized_pnl: float
    realized_pnl: float = 0
    side: str

class Portfolio(BaseModel):
    total_value: float
    cash: float
    positions: List[Position]
    daily_pnl: float
    total_pnl: float