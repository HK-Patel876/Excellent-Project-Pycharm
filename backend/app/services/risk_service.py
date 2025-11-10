import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from app.models.trading_models import Position, Portfolio

class RiskService:
    def __init__(self):
        self.max_position_size = 0.1  # 10% of portfolio per position
        self.max_daily_loss = 0.02   # 2% max daily loss
        self.max_portfolio_risk = 0.05  # 5% max portfolio risk
        self.stop_loss_pct = 0.02    # 2% stop loss
        self.take_profit_pct = 0.04  # 4% take profit
    
    def calculate_position_size(
        self, 
        portfolio_value: float, 
        entry_price: float, 
        confidence: float,
        volatility: float
    ) -> float:
        """Calculate optimal position size based on risk parameters"""
        # Base position size
        base_size = portfolio_value * self.max_position_size
        
        # Adjust for confidence
        confidence_adjusted = base_size * confidence
        
        # Adjust for volatility (reduce size for high volatility)
        if volatility > 0.05:  # 5% volatility threshold
            volatility_factor = 0.05 / volatility
            confidence_adjusted *= volatility_factor
        
        # Calculate quantity
        quantity = confidence_adjusted / entry_price
        
        return max(1, int(quantity))  # At least 1 share
    
    def validate_order(
        self, 
        order_data: Dict, 
        portfolio: Portfolio,
        current_positions: List[Position]
    ) -> Dict[str, any]:
        """Validate if order meets risk criteria"""
        symbol = order_data['symbol']
        quantity = order_data['quantity']
        price = order_data.get('price', 0)
        
        # Calculate order value
        order_value = quantity * price if price > 0 else quantity * portfolio.positions[0].current_price
        
        # Check position size limit
        if order_value > portfolio.total_value * self.max_position_size:
            return {
                'allowed': False,
                'reason': f'Order size {order_value:.2f} exceeds maximum position size'
            }
        
        # Check if already at position limit
        current_position = next((p for p in current_positions if p.symbol == symbol), None)
        if current_position:
            new_position_value = abs(current_position.quantity + quantity) * price
            if new_position_value > portfolio.total_value * self.max_position_size:
                return {
                    'allowed': False,
                    'reason': 'Adding to position would exceed maximum size'
                }
        
        # Check daily loss limit (simplified)
        if portfolio.daily_pnl < -portfolio.total_value * self.max_daily_loss:
            return {
                'allowed': False,
                'reason': 'Daily loss limit reached'
            }
        
        return {'allowed': True, 'reason': 'OK'}
    
    def calculate_var(
        self, 
        portfolio: Portfolio, 
        confidence_level: float = 0.95,
        time_horizon: int = 1
    ) -> float:
        """Calculate Value at Risk for the portfolio"""
        # Simplified VaR calculation
        # In practice, you'd use historical simulation or Monte Carlo
        portfolio_volatility = 0.15  # Placeholder - should be calculated from positions
        var = portfolio.total_value * portfolio_volatility * 2.33  # 99% confidence
        
        return var
    
    def calculate_stop_loss_take_profit(
        self, 
        entry_price: float, 
        side: str
    ) -> Dict[str, float]:
        """Calculate stop loss and take profit levels"""
        if side.lower() == 'buy':
            stop_loss = entry_price * (1 - self.stop_loss_pct)
            take_profit = entry_price * (1 + self.take_profit_pct)
        else:  # sell/short
            stop_loss = entry_price * (1 + self.stop_loss_pct)
            take_profit = entry_price * (1 - self.take_profit_pct)
        
        return {
            'stop_loss': stop_loss,
            'take_profit': take_profit
        }