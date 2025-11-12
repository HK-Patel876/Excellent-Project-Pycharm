try:
    from backend.app.models.trading_models import OrderSide, OrderType, OrderStatus, TradingDecision, MarketState, OrderRequest, Position, Portfolio  # re-export
except Exception:
    # Provide lightweight fallbacks when pydantic is not installed
    from enum import Enum
    from dataclasses import dataclass, asdict
    from typing import List, Dict, Any, Optional
    from datetime import datetime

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

    @dataclass
    class TradingDecision:
        symbol: str
        action: str
        confidence: float
        reason: str
        timestamp: Optional[datetime] = None
        suggested_quantity: Optional[float] = None
        suggested_price: Optional[float] = None

        def dict(self):
            return asdict(self)

    @dataclass
    class MarketState:
        symbol: str
        timestamp: datetime
        price: float
        volume: float
        indicators: Dict[str, Any]
        sentiment: Optional[float] = None
        volatility: Optional[float] = None

    @dataclass
    class OrderRequest:
        symbol: str
        side: OrderSide
        order_type: OrderType
        quantity: float
        price: Optional[float] = None
        stop_price: Optional[float] = None
        time_in_force: str = "gtc"

        def dict(self):
            return asdict(self)

    @dataclass
    class Position:
        symbol: str
        quantity: float
        entry_price: float
        current_price: float
        unrealized_pnl: float
        realized_pnl: float = 0
        side: str = ""

    @dataclass
    class Portfolio:
        total_value: float
        cash: float
        positions: List[Position]
        daily_pnl: float
        total_pnl: float

__all__ = [
    "OrderSide", "OrderType", "OrderStatus", "TradingDecision",
    "MarketState", "OrderRequest", "Position", "Portfolio"
]
