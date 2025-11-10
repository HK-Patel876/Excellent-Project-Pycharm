import asyncio
from typing import List, Dict, Optional
from app.models.trading_models import OrderRequest, Portfolio, Position, TradingDecision
from app.db.repos.trading_repo import TradingRepo
from data_pipeline.connectors.alpaca_connector import AlpacaConnector
from data_pipeline.connectors.binance_connector import BinanceConnector
from app.services.ai_service import AIService
from app.services.risk_service import RiskService
from app.utils.logging import trading_logger


class TradingService:
    def __init__(self):
        self.alpaca_connector = AlpacaConnector()
        self.binance_connector = BinanceConnector()
        self.trading_repo = TradingRepo()
        self.ai_service = AIService()
        self.risk_service = RiskService()
        self.is_trading_active = False

    async def place_order(self, order_request: OrderRequest) -> Dict:
        """Place a trading order"""
        try:
            trading_logger.info(
                f"Placing {order_request.side} order for {order_request.quantity} "
                f"shares of {order_request.symbol}"
            )

            # Determine which connector to use based on symbol
            if self._is_crypto_symbol(order_request.symbol):
                order_result = await self.binance_connector.place_order(
                    symbol=order_request.symbol,
                    order_type=order_request.order_type.value,
                    side=order_request.side.value,
                    quantity=order_request.quantity,
                    price=order_request.price
                )
            else:
                order_result = await self.alpaca_connector.place_order(
                    symbol=order_request.symbol,
                    qty=order_request.quantity,
                    side=order_request.side.value,
                    order_type=order_request.order_type.value,
                    limit_price=order_request.price
                )

            # Store order in database
            if order_result and 'id' in order_result:
                await self.trading_repo.create_order({
                    'symbol': order_request.symbol,
                    'order_type': order_request.order_type.value,
                    'side': order_request.side.value,
                    'quantity': order_request.quantity,
                    'price': order_request.price,
                    'status': order_result.get('status', 'pending')
                })

            return order_result

        except Exception as e:
            trading_logger.error(f"Error placing order: {e}")
            return {'error': str(e)}

    async def get_positions(self) -> List[Position]:
        """Get current positions from all brokers"""
        try:
            positions = []

            # Get stock positions from Alpaca
            alpaca_positions = await self.alpaca_connector.get_positions()
            for pos in alpaca_positions:
                positions.append(Position(
                    symbol=pos['symbol'],
                    quantity=pos['qty'],
                    entry_price=pos['avg_entry_price'],
                    current_price=pos['current_price'],
                    unrealized_pnl=pos['unrealized_pl'],
                    side='long' if float(pos['qty']) > 0 else 'short'
                ))

            # Get crypto positions from Binance
            binance_balance = await self.binance_connector.get_balance()
            for symbol, balance in binance_balance.get('total', {}).items():
                if float(balance) > 0 and symbol in ['BTC', 'ETH', 'ADA', 'DOT', 'SOL']:
                    # Get current price for P&L calculation
                    ticker = await self.binance_connector.get_ticker(f"{symbol}/USDT")
                    current_price = ticker.get('last', 0)

                    positions.append(Position(
                        symbol=f"{symbol}/USDT",
                        quantity=float(balance),
                        entry_price=current_price,  # Simplified - would need actual entry prices
                        current_price=current_price,
                        unrealized_pnl=0,  # Simplified calculation
                        side='long'
                    ))

            return positions

        except Exception as e:
            trading_logger.error(f"Error getting positions: {e}")
            return []

    async def get_portfolio(self) -> Portfolio:
        """Get portfolio information"""
        try:
            positions = await self.get_positions()

            # Calculate portfolio metrics
            total_value = 0
            cash = 0
            unrealized_pnl = 0
            realized_pnl = 0

            for position in positions:
                position_value = position.quantity * position.current_price
                total_value += position_value
                unrealized_pnl += position.unrealized_pnl

            # Get account info for cash
            account_info = await self.alpaca_connector.get_account_info()
            cash = account_info.get('cash', 0)
            total_value += cash

            # Calculate daily P&L (simplified)
            daily_pnl = unrealized_pnl * 0.01  # Placeholder calculation

            return Portfolio(
                total_value=total_value,
                cash=cash,
                positions=positions,
                daily_pnl=daily_pnl,
                total_pnl=unrealized_pnl + realized_pnl
            )

        except Exception as e:
            trading_logger.error(f"Error getting portfolio: {e}")
            return Portfolio(
                total_value=0,
                cash=0,
                positions=[],
                daily_pnl=0,
                total_pnl=0
            )

    async def get_ai_decision(self, symbol: str) -> TradingDecision:
        """Get AI trading decision for a symbol"""
        try:
            # Get current market state
            market_state = await self._get_market_state(symbol)

            if not market_state:
                return TradingDecision(
                    symbol=symbol,
                    action="HOLD",
                    confidence=0.0,
                    reason="No market data available"
                )

            # Get AI prediction
            decision = await self.ai_service.predict(symbol, market_state)

            return decision

        except Exception as e:
            trading_logger.error(f"Error getting AI decision for {symbol}: {e}")
            return TradingDecision(
                symbol=symbol,
                action="HOLD",
                confidence=0.0,
                reason=f"Error: {str(e)}"
            )

    async def _get_market_state(self, symbol: str) -> Optional[Dict]:
        """Get current market state for AI decision"""
        try:
            # Get real-time data
            if self._is_crypto_symbol(symbol):
                ticker = await self.binance_connector.get_ticker(symbol)
                market_data = {
                    'symbol': symbol,
                    'timestamp': ticker.get('timestamp'),
                    'price': ticker.get('last'),
                    'volume': ticker.get('volume'),
                    'bid': ticker.get('bid'),
                    'ask': ticker.get('ask')
                }
            else:
                market_data = await self.alpaca_connector.get_real_time_data(symbol)

            # Get technical indicators (simplified)
            indicators = {
                'rsi': 50,  # Placeholder - would be calculated from recent data
                'macd': 0,
                'volatility': 0.02
            }

            return {
                'symbol': symbol,
                'timestamp': market_data.get('timestamp'),
                'price': market_data.get('price'),
                'volume': market_data.get('volume'),
                'indicators': indicators,
                'sentiment': 0.5,  # Placeholder for sentiment analysis
                'volatility': indicators['volatility']
            }

        except Exception as e:
            trading_logger.error(f"Error getting market state for {symbol}: {e}")
            return None

    def _is_crypto_symbol(self, symbol: str) -> bool:
        """Check if symbol is a cryptocurrency"""
        crypto_indicators = ['BTC', 'ETH', 'ADA', 'DOT', 'SOL', 'XRP', 'USDT']
        return any(indicator in symbol.upper() for indicator in crypto_indicators)

    async def start_trading(self):
        """Start automated trading"""
        self.is_trading_active = True
        trading_logger.info("Automated trading started")

        # Start trading loop
        asyncio.create_task(self._trading_loop())

    async def stop_trading(self):
        """Stop automated trading"""
        self.is_trading_active = False
        trading_logger.info("Automated trading stopped")

    async def _trading_loop(self):
        """Main trading loop"""
        while self.is_trading_active:
            try:
                # Get portfolio and risk assessment
                portfolio = await self.get_portfolio()

                # Monitor positions and manage risk
                await self._manage_positions(portfolio)

                # Look for new trading opportunities
                await self._scan_for_opportunities(portfolio)

                # Wait before next iteration
                await asyncio.sleep(60)  # Check every minute

            except Exception as e:
                trading_logger.error(f"Error in trading loop: {e}")
                await asyncio.sleep(30)  # Wait 30 seconds before retry

    async def _manage_positions(self, portfolio: Portfolio):
        """Manage existing positions (stop loss, take profit)"""
        for position in portfolio.positions:
            try:
                # Calculate current P&L percentage
                pnl_pct = (position.unrealized_pnl / (position.entry_price * position.quantity)) * 100

                # Check for stop loss
                stop_loss_pct = -self.risk_service.stop_loss_pct * 100
                if pnl_pct <= stop_loss_pct:
                    trading_logger.info(f"Stop loss triggered for {position.symbol}")
                    await self.place_order(OrderRequest(
                        symbol=position.symbol,
                        side="SELL" if position.side == "long" else "BUY",
                        order_type="MARKET",
                        quantity=abs(position.quantity)
                    ))

                # Check for take profit
                take_profit_pct = self.risk_service.take_profit_pct * 100
                if pnl_pct >= take_profit_pct:
                    trading_logger.info(f"Take profit triggered for {position.symbol}")
                    await self.place_order(OrderRequest(
                        symbol=position.symbol,
                        side="SELL" if position.side == "long" else "BUY",
                        order_type="MARKET",
                        quantity=abs(position.quantity)
                    ))

            except Exception as e:
                trading_logger.error(f"Error managing position {position.symbol}: {e}")

    async def _scan_for_opportunities(self, portfolio: Portfolio):
        """Scan for new trading opportunities"""
        try:
            # Define symbols to monitor
            symbols_to_monitor = [
                'AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN',
                'BTC/USDT', 'ETH/USDT', 'ADA/USDT'
            ]

            for symbol in symbols_to_monitor:
                if not self.is_trading_active:
                    break

                # Get AI decision
                decision = await self.get_ai_decision(symbol)

                # Check if we should act on this decision
                if (decision.action in ['BUY', 'SELL'] and
                        decision.confidence > 0.7 and
                        await self._should_trade(symbol, portfolio)):
                    trading_logger.info(
                        f"Executing {decision.action} on {symbol} "
                        f"(confidence: {decision.confidence:.2f})"
                    )

                    # Place the trade
                    await self.place_order(OrderRequest(
                        symbol=symbol,
                        side="BUY" if decision.action == "BUY" else "SELL",
                        order_type="MARKET",
                        quantity=100  # Placeholder - would use position sizing
                    ))

                # Small delay to avoid rate limiting
                await asyncio.sleep(1)

        except Exception as e:
            trading_logger.error(f"Error scanning for opportunities: {e}")

    async def _should_trade(self, symbol: str, portfolio: Portfolio) -> bool:
        """Check if we should place a trade based on risk and current positions"""
        # Check if we already have a position in this symbol
        current_position = next(
            (p for p in portfolio.positions if p.symbol == symbol),
            None
        )

        if current_position:
            # Already have a position, be cautious about adding more
            position_value = current_position.quantity * current_position.current_price
            if position_value > portfolio.total_value * 0.05:  # 5% of portfolio
                return False

        # Check daily loss limit
        if portfolio.daily_pnl < -portfolio.total_value * self.risk_service.max_daily_loss:
            return False

        return True