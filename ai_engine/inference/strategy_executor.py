import asyncio
import pandas as pd
from typing import Dict, List
from datetime import datetime
from app.services.trading_service import TradingService
from app.services.risk_service import RiskService
from app.db.repos.trading_repo import TradingRepo
from app.models.trading_models import OrderRequest, OrderSide, OrderType
from app.utils.logging import trading_logger

class StrategyExecutor:
    def __init__(self):
        self.trading_service = TradingService()
        self.risk_service = RiskService()
        self.active_strategies = {}
    
    async def execute_trade(self, symbol: str, action: str, confidence: float, reason: str = ""):
        """Execute a trade based on AI signal"""
        try:
            trading_logger.info(f"Executing trade: {symbol} {action} (confidence: {confidence:.2f})")
            
            # Get current market data
            market_data = await self.trading_service.get_market_data(symbol)
            if not market_data:
                trading_logger.error(f"No market data for {symbol}")
                return False
            
            current_price = market_data.get('price', 0)
            if current_price <= 0:
                trading_logger.error(f"Invalid price for {symbol}: {current_price}")
                return False
            
            # Get portfolio information
            portfolio = await self.trading_service.get_portfolio()
            positions = await self.trading_service.get_positions()
            
            # Calculate position size
            position_size = self.risk_service.calculate_position_size(
                portfolio.total_value,
                current_price,
                confidence,
                market_data.get('volatility', 0.02)
            )
            
            if position_size <= 0:
                trading_logger.warning(f"Zero position size calculated for {symbol}")
                return False
            
            # Create order request
            order_request = OrderRequest(
                symbol=symbol,
                side=OrderSide.BUY if action.upper() == 'BUY' else OrderSide.SELL,
                order_type=OrderType.MARKET,
                quantity=position_size,
                price=current_price
            )
            
            # Validate with risk service
            risk_check = self.risk_service.validate_order(
                order_request.dict(), portfolio, positions
            )
            
            if not risk_check['allowed']:
                trading_logger.warning(f"Risk check failed for {symbol}: {risk_check['reason']}")
                return False
            
            # Place order
            order_result = await self.trading_service.place_order(order_request)
            
            if order_result and order_result.get('status') in ['filled', 'accepted']:
                trading_logger.info(
                    f"Successfully executed {action} order for {position_size} shares of {symbol} "
                    f"at ${current_price:.2f}"
                )
                
                # Log the trade decision
                await self._log_trading_decision(
                    symbol=symbol,
                    action=action,
                    confidence=confidence,
                    price=current_price,
                    quantity=position_size,
                    reason=reason
                )
                
                return True
            else:
                trading_logger.error(f"Order failed for {symbol}: {order_result}")
                return False
                
        except Exception as e:
            trading_logger.error(f"Error executing trade for {symbol}: {e}")
            return False
    
    async def execute_mean_reversion_strategy(self, symbol: str, data: pd.DataFrame):
        """Execute mean reversion strategy"""
        try:
            if len(data) < 20:
                return
            
            current_price = data['close'].iloc[-1]
            sma_20 = data['sma_20'].iloc[-1]
            z_score = (current_price - sma_20) / data['close'].rolling(20).std().iloc[-1]
            
            # Mean reversion logic
            if z_score < -2.0:  # 2 standard deviations below mean
                await self.execute_trade(
                    symbol=symbol,
                    action='BUY',
                    confidence=0.7,
                    reason=f"Mean reversion: z-score {z_score:.2f}"
                )
            elif z_score > 2.0:  # 2 standard deviations above mean
                await self.execute_trade(
                    symbol=symbol,
                    action='SELL',
                    confidence=0.7,
                    reason=f"Mean reversion: z-score {z_score:.2f}"
                )
                
        except Exception as e:
            trading_logger.error(f"Error in mean reversion strategy for {symbol}: {e}")
    
    async def execute_momentum_strategy(self, symbol: str, data: pd.DataFrame):
        """Execute momentum strategy"""
        try:
            if len(data) < 50:
                return
            
            # Calculate momentum indicators
            rsi = data['rsi'].iloc[-1] if 'rsi' in data.columns else 50
            macd = data['macd'].iloc[-1] if 'macd' in data.columns else 0
            macd_signal = data['macd_signal'].iloc[-1] if 'macd_signal' in data.columns else 0
            
            # Momentum logic
            if rsi < 30 and macd > macd_signal:  # Oversold and bullish MACD
                await self.execute_trade(
                    symbol=symbol,
                    action='BUY',
                    confidence=0.6,
                    reason=f"Momentum: RSI {rsi:.1f}, MACD bullish"
                )
            elif rsi > 70 and macd < macd_signal:  # Overbought and bearish MACD
                await self.execute_trade(
                    symbol=symbol,
                    action='SELL',
                    confidence=0.6,
                    reason=f"Momentum: RSI {rsi:.1f}, MACD bearish"
                )
                
        except Exception as e:
            trading_logger.error(f"Error in momentum strategy for {symbol}: {e}")
    
    async def _log_trading_decision(self, symbol: str, action: str, confidence: float, 
                                  price: float, quantity: float, reason: str):
        """Log trading decision to database"""
        try:
            trading_repo = TradingRepo()
            
            await trading_repo.create_order({
                'symbol': symbol,
                'order_type': 'market',
                'side': action.lower(),
                'quantity': quantity,
                'price': price,
                'ai_confidence': confidence,
                'ai_strategy': 'ai_ensemble',
                'ai_reason': reason
            })
            
        except Exception as e:
            trading_logger.error(f"Error logging trading decision: {e}")
    
    async def run_portfolio_rebalance(self):
        """Run portfolio rebalancing strategy"""
        try:
            portfolio = await self.trading_service.get_portfolio()
            positions = await self.trading_service.get_positions()
            
            # Simple rebalancing logic
            target_allocation = 0.1  # 10% per position
            max_positions = 10
            
            # Close positions that are too small or too large
            for position in positions:
                position_value = position.quantity * position.current_price
                allocation = position_value / portfolio.total_value
                
                if allocation < 0.01:  # Less than 1% allocation
                    await self.execute_trade(
                        symbol=position.symbol,
                        action='SELL',
                        confidence=0.8,
                        reason="Portfolio rebalancing: position too small"
                    )
                elif allocation > 0.15:  # More than 15% allocation
                    await self.execute_trade(
                        symbol=position.symbol,
                        action='SELL',
                        confidence=0.8,
                        reason="Portfolio rebalancing: position too large"
                    )
                    
        except Exception as e:
            trading_logger.error(f"Error in portfolio rebalancing: {e}")