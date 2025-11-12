"""Re-export trading models from backend if available, otherwise use
the local fallback definitions in `app.models` package."""
try:
    from backend.app.models.trading_models import (
        OrderSide, OrderType, OrderStatus, TradingDecision,
        MarketState, OrderRequest, Position, Portfolio
    )
except Exception:
    # Import fallback dataclasses defined in app.models.__init__
    from . import OrderSide, OrderType, OrderStatus, TradingDecision, MarketState, OrderRequest, Position, Portfolio

__all__ = [
    "OrderSide", "OrderType", "OrderStatus", "TradingDecision",
    "MarketState", "OrderRequest", "Position", "Portfolio"
]
