from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from typing import List, Dict, Optional
from app.db.database import TradingOrder, Position, get_db

class TradingRepo:
    def __init__(self, db: Session = None):
        self.db = db
    
    async def create_order(self, order_data: Dict) -> TradingOrder:
        """Create a new trading order"""
        try:
            order = TradingOrder(
                order_id=f"ORD_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}",
                symbol=order_data['symbol'],
                order_type=order_data.get('order_type', 'market'),
                side=order_data['side'],
                quantity=order_data['quantity'],
                price=order_data.get('price'),
                status='pending',
                ai_confidence=order_data.get('ai_confidence', 0.0),
                ai_strategy=order_data.get('ai_strategy', 'unknown'),
                ai_reason=order_data.get('ai_reason', '')
            )
            
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            
            return order
            
        except Exception as e:
            self.db.rollback()
            print(f"Error creating order: {e}")
            raise
    
    async def get_orders(
        self, 
        symbol: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100
    ) -> List[TradingOrder]:
        """Get trading orders with optional filters"""
        try:
            query = self.db.query(TradingOrder)
            
            if symbol:
                query = query.filter(TradingOrder.symbol == symbol)
            if status:
                query = query.filter(TradingOrder.status == status)
            
            orders = query.order_by(desc(TradingOrder.created_at)).limit(limit).all()
            return orders
            
        except Exception as e:
            print(f"Error getting orders: {e}")
            return []
    
    async def update_order_status(
        self, 
        order_id: str, 
        status: str,
        filled_quantity: float = None,
        filled_price: float = None
    ) -> bool:
        """Update order status"""
        try:
            order = self.db.query(TradingOrder).filter(TradingOrder.order_id == order_id).first()
            if order:
                order.status = status
                if filled_quantity is not None:
                    order.filled_quantity = filled_quantity
                if filled_price is not None:
                    order.filled_price = filled_price
                order.updated_at = datetime.utcnow()
                
                self.db.commit()
                return True
            return False
            
        except Exception as e:
            self.db.rollback()
            print(f"Error updating order status: {e}")
            return False
    
    async def create_or_update_position(self, position_data: Dict) -> Position:
        """Create or update a position"""
        try:
            # Check if position exists
            position = self.db.query(Position).filter(
                Position.symbol == position_data['symbol']
            ).first()
            
            if position:
                # Update existing position
                position.quantity = position_data['quantity']
                position.current_price = position_data['current_price']
                position.unrealized_pnl = position_data['unrealized_pnl']
                position.updated_at = datetime.utcnow()
            else:
                # Create new position
                position = Position(
                    symbol=position_data['symbol'],
                    quantity=position_data['quantity'],
                    entry_price=position_data['entry_price'],
                    current_price=position_data['current_price'],
                    unrealized_pnl=position_data['unrealized_pnl'],
                    side=position_data.get('side', 'long')
                )
                self.db.add(position)
            
            self.db.commit()
            self.db.refresh(position)
            return position
            
        except Exception as e:
            self.db.rollback()
            print(f"Error creating/updating position: {e}")
            raise
    
    async def get_positions(self) -> List[Position]:
        """Get all current positions"""
        try:
            positions = self.db.query(Position).all()
            return positions
        except Exception as e:
            print(f"Error getting positions: {e}")
            return []