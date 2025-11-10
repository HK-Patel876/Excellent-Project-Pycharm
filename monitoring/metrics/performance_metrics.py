import pandas as pd
import numpy as np
from typing import Dict, List
from app.models.trading_models import Portfolio, Position

class PerformanceMetrics:
    def calculate(self, portfolio: Portfolio, positions: List[Position]) -> Dict:
        """Calculate performance metrics"""
        total_value = portfolio.total_value
        cash = portfolio.cash
        daily_pnl = portfolio.daily_pnl
        total_pnl = portfolio.total_pnl

        # Calculate position values and PnL
        position_values = [pos.quantity * pos.current_price for pos in positions]
        unrealized_pnl = [pos.unrealized_pnl for pos in positions]
        realized_pnl = [pos.realized_pnl for pos in positions]

        total_unrealized_pnl = sum(unrealized_pnl)
        total_realized_pnl = sum(realized_pnl)

        # Calculate drawdown (simplified)
        drawdown = self._calculate_drawdown(portfolio)

        # Calculate Sharpe ratio (simplified, would need historical returns)
        sharpe_ratio = self._calculate_sharpe_ratio(portfolio, positions)

        # Calculate win rate (would need trade history)
        win_rate = self._calculate_win_rate(positions)

        return {
            'total_value': total_value,
            'cash': cash,
            'daily_pnl': daily_pnl,
            'total_pnl': total_pnl,
            'unrealized_pnl': total_unrealized_pnl,
            'realized_pnl': total_realized_pnl,
            'drawdown': drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'position_count': len(positions),
            'timestamp': pd.Timestamp.now()
        }

    def _calculate_drawdown(self, portfolio: Portfolio) -> float:
        """Calculate portfolio drawdown (simplified)"""
        # In a real system, you would have historical portfolio values
        # For now, we return a placeholder
        return 0.0

    def _calculate_sharpe_ratio(self, portfolio: Portfolio, positions: List[Position]) -> float:
        """Calculate Sharpe ratio (simplified)"""
        # In a real system, you would calculate based on historical returns
        # For now, we return a placeholder
        return 0.0

    def _calculate_win_rate(self, positions: List[Position]) -> float:
        """Calculate win rate from positions"""
        if not positions:
            return 0.0

        winning_positions = [pos for pos in positions if pos.unrealized_pnl > 0]
        return len(winning_positions) / len(positions)

    def calculate_returns_series(self, historical_values: List[float]) -> List[float]:
        """Calculate returns series from historical values"""
        returns = []
        for i in range(1, len(historical_values)):
            ret = (historical_values[i] - historical_values[i-1]) / historical_values[i-1]
            returns.append(ret)
        return returns

    def calculate_volatility(self, returns: List[float]) -> float:
        """Calculate volatility from returns"""
        if not returns:
            return 0.0
        return np.std(returns) * np.sqrt(252)  # Annualized