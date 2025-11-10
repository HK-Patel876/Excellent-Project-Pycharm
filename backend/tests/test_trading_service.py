import pytest
from app.services.trading_service import TradingService
from app.services.risk_service import RiskService
from app.models.trading_models import Portfolio, Position

class TestTradingService:
    def setup_method(self):
        self.trading_service = TradingService()
        self.risk_service = RiskService()
        
        # Sample portfolio for testing
        self.sample_portfolio = Portfolio(
            total_value=100000,
            cash=20000,
            positions=[
                Position(
                    symbol='AAPL',
                    quantity=100,
                    entry_price=150,
                    current_price=155,
                    unrealized_pnl=500,
                    side='long'
                )
            ],
            daily_pnl=100,
            total_pnl=1500
        )
    
    def test_position_sizing(self):
        """Test position sizing calculations"""
        position_size = self.risk_service.calculate_position_size(
            portfolio_value=100000,
            entry_price=100,
            confidence=0.8,
            volatility=0.02
        )
        
        assert position_size > 0
        assert position_size <= 100000 * 0.1 / 100  # Max position size
    
    def test_risk_validation(self):
        """Test risk validation logic"""
        order_data = {
            'symbol': 'TSLA',
            'quantity': 50,
            'price': 200
        }
        
        result = self.risk_service.validate_order(
            order_data,
            self.sample_portfolio,
            self.sample_portfolio.positions
        )
        
        assert 'allowed' in result
        assert isinstance(result['allowed'], bool)
    
    def test_stop_loss_calculation(self):
        """Test stop loss and take profit calculations"""
        levels = self.risk_service.calculate_stop_loss_take_profit(
            entry_price=100,
            side='buy'
        )
        
        assert 'stop_loss' in levels
        assert 'take_profit' in levels
        assert levels['stop_loss'] < 100  # For long position
        assert levels['take_profit'] > 100  # For long position