from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from app.services.trading_service import TradingService
from app.services.risk_service import RiskService
from app.models.trading_models import OrderRequest, Portfolio, TradingDecision
from app.db.repos.trading_repo import TradingRepo
from app.db.database import get_db

router = APIRouter()

@router.post("/order")
async def place_order(
    order_request: OrderRequest,
    trading_service: TradingService = Depends(TradingService),
    risk_service: RiskService = Depends(RiskService)
):
    """Place a new trading order"""
    try:
        # Validate order with risk service
        portfolio = await trading_service.get_portfolio()
        positions = await trading_service.get_positions()
        
        risk_validation = risk_service.validate_order(
            order_request.dict(), portfolio, positions
        )
        
        if not risk_validation['allowed']:
            raise HTTPException(status_code=400, detail=risk_validation['reason'])
        
        # Place order
        order_result = await trading_service.place_order(order_request)
        return order_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders")
async def get_orders(
    symbol: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
    trading_repo: TradingRepo = Depends(TradingRepo)
):
    """Get trading orders"""
    try:
        orders = await trading_repo.get_orders(symbol, status, limit)
        return {
            "orders": [
                {
                    "order_id": order.order_id,
                    "symbol": order.symbol,
                    "side": order.side,
                    "type": order.order_type,
                    "quantity": order.quantity,
                    "price": order.price,
                    "status": order.status,
                    "created_at": order.created_at
                }
                for order in orders
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions")
async def get_positions(
    trading_service: TradingService = Depends(TradingService)
):
    """Get current positions"""
    try:
        positions = await trading_service.get_positions()
        return {"positions": positions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio")
async def get_portfolio(
    trading_service: TradingService = Depends(TradingService)
):
    """Get portfolio information"""
    try:
        portfolio = await trading_service.get_portfolio()
        return portfolio
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai-decision")
async def get_ai_decision(
    symbol: str,
    trading_service: TradingService = Depends(TradingService)
):
    """Get AI trading decision for a symbol"""
    try:
        decision = await trading_service.get_ai_decision(symbol)
        return decision
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))