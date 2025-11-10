import asyncio
import logging
from datetime import datetime
from monitoring.alerts.telegram_alert import TelegramAlert
from monitoring.metrics.performance_metrics import PerformanceMetrics
from monitoring.metrics.risk_metrics import RiskMetrics
from app.services.data_service import DataService
from app.services.trading_service import TradingService
from app.db.database import get_db
from app.utils.logging import system_logger

class MonitoringSystem:
    def __init__(self):
        self.telegram_alert = TelegramAlert()
        self.performance_metrics = PerformanceMetrics()
        self.risk_metrics = RiskMetrics()
        self.data_service = DataService()
        self.trading_service = TradingService()
        self.running = False

    async def start(self):
        """Start the monitoring system"""
        self.running = True
        system_logger.info("Starting Monitoring System...")

        try:
            # Start monitoring tasks
            asyncio.create_task(self.monitor_system_health())
            asyncio.create_task(self.monitor_performance())
            asyncio.create_task(self.monitor_risk())
            asyncio.create_task(self.monitor_data_pipeline())

            system_logger.info("Monitoring System started successfully")

            # Keep the monitoring system running
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            system_logger.error(f"Error in Monitoring System: {e}")
            self.running = False

    async def stop(self):
        """Stop the monitoring system"""
        self.running = False
        system_logger.info("Stopping Monitoring System...")

    async def monitor_system_health(self):
        """Monitor overall system health"""
        while self.running:
            try:
                # Check database connection
                db = next(get_db())
                db_status = await self._check_database_health(db)

                # Check Redis connection
                redis_status = await self._check_redis_health()

                # Check external API connections
                api_status = await self._check_api_health()

                # Send alert if any component is down
                if not all([db_status, redis_status, api_status]):
                    message = (
                        "System Health Alert:\n"
                        f"Database: {'OK' if db_status else 'DOWN'}\n"
                        f"Redis: {'OK' if redis_status else 'DOWN'}\n"
                        f"APIs: {'OK' if api_status else 'DOWN'}"
                    )
                    await self.telegram_alert.send_alert(message)

                await asyncio.sleep(60)  # Check every minute

            except Exception as e:
                system_logger.error(f"Error in system health monitoring: {e}")
                await asyncio.sleep(30)

    async def monitor_performance(self):
        """Monitor trading performance"""
        while self.running:
            try:
                portfolio = await self.trading_service.get_portfolio()
                positions = await self.trading_service.get_positions()

                # Calculate performance metrics
                metrics = self.performance_metrics.calculate(portfolio, positions)

                # Check for significant drawdown
                if metrics['drawdown'] > 0.05:  # 5% drawdown
                    message = (
                        "Performance Alert:\n"
                        f"Drawdown: {metrics['drawdown']:.2%}\n"
                        f"Daily PnL: {metrics['daily_pnl']:.2f}\n"
                        f"Total PnL: {metrics['total_pnl']:.2f}"
                    )
                    await self.telegram_alert.send_alert(message)

                # Log performance metrics
                system_logger.info(f"Performance Metrics: {metrics}")

                await asyncio.sleep(300)  # Check every 5 minutes

            except Exception as e:
                system_logger.error(f"Error in performance monitoring: {e}")
                await asyncio.sleep(60)

    async def monitor_risk(self):
        """Monitor risk metrics"""
        while self.running:
            try:
                portfolio = await self.trading_service.get_portfolio()
                positions = await self.trading_service.get_positions()

                # Calculate risk metrics
                risk_metrics = self.risk_metrics.calculate(portfolio, positions)

                # Check for risk threshold breaches
                if risk_metrics['var'] > portfolio.total_value * 0.02:  # 2% VaR
                    message = (
                        "Risk Alert:\n"
                        f"VaR: {risk_metrics['var']:.2f}\n"
                        f"Expected Shortfall: {risk_metrics['expected_shortfall']:.2f}\n"
                        f"Portfolio Value: {portfolio.total_value:.2f}"
                    )
                    await self.telegram_alert.send_alert(message)

                await asyncio.sleep(300)  # Check every 5 minutes

            except Exception as e:
                system_logger.error(f"Error in risk monitoring: {e}")
                await asyncio.sleep(60)

    async def monitor_data_pipeline(self):
        """Monitor data pipeline health"""
        while self.running:
            try:
                # Check data freshness
                symbols = await self.data_service.get_monitored_symbols()
                for symbol in symbols:
                    latest_data = await self.data_service.get_latest_data(symbol)
                    if latest_data:
                        data_age = datetime.utcnow() - latest_data['timestamp']
                        if data_age.total_seconds() > 300:  # 5 minutes
                            message = f"Data Stale Alert: {symbol} data is {data_age.total_seconds()} seconds old"
                            await self.telegram_alert.send_alert(message)

                await asyncio.sleep(60)  # Check every minute

            except Exception as e:
                system_logger.error(f"Error in data pipeline monitoring: {e}")
                await asyncio.sleep(30)

    async def _check_database_health(self, db) -> bool:
        """Check database health"""
        try:
            # Execute a simple query
            await db.execute("SELECT 1")
            return True
        except Exception:
            return False

    async def _check_redis_health(self) -> bool:
        """Check Redis health"""
        try:
            from data_pipeline.storage.redis_db import RedisDB
            redis_db = RedisDB()
            return await redis_db.connect()
        except Exception:
            return False

    async def _check_api_health(self) -> bool:
        """Check external API health"""
        try:
            # Check Alpaca
            from data_pipeline.connectors.alpaca_connector import AlpacaConnector
            alpaca = AlpacaConnector()
            account = await alpaca.get_account_info()
            if account:
                return True
            return False
        except Exception:
            return False

async def main():
    """Main function to run the monitoring system"""
    monitoring_system = MonitoringSystem()
    try:
        await monitoring_system.start()
    except KeyboardInterrupt:
        system_logger.info("Received interrupt signal, shutting down...")
        await monitoring_system.stop()
    except Exception as e:
        system_logger.error(f"Unexpected error: {e}")
        await monitoring_system.stop()

if __name__ == "__main__":
    asyncio.run(main())