import asyncio
import time
import logging
from datetime import datetime
from data_pipeline.connectors.alpaca_connector import AlpacaConnector
from data_pipeline.connectors.binance_connector import BinanceConnector
from data_pipeline.processors.data_processor import DataProcessor
from data_pipeline.storage.timescale_db import TimescaleDB
from app.utils.logging import data_logger

class DataPipeline:
    def __init__(self):
        self.alpaca_connector = AlpacaConnector()
        self.binance_connector = BinanceConnector()
        self.data_processor = DataProcessor()
        self.timescale_db = TimescaleDB()
        self.running = False
        
        # Symbols to monitor
        self.stock_symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN']
        self.crypto_symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'DOT/USDT']
    
    async def start(self):
        """Start the data pipeline"""
        self.running = True
        data_logger.info("Starting data pipeline...")
        
        try:
            # Initialize database connection
            await self.timescale_db.connect()
            
            # Start real-time data collection
            asyncio.create_task(self.collect_real_time_data())
            
            # Start historical data updates
            asyncio.create_task(self.update_historical_data())
            
            # Start data processing
            asyncio.create_task(self.process_data_stream())
            
            data_logger.info("Data pipeline started successfully")
            
            # Keep the pipeline running
            while self.running:
                await asyncio.sleep(1)
                
        except Exception as e:
            data_logger.error(f"Error in data pipeline: {e}")
            self.running = False
    
    async def stop(self):
        """Stop the data pipeline"""
        self.running = False
        data_logger.info("Stopping data pipeline...")
    
    async def collect_real_time_data(self):
        """Collect real-time data from various sources"""
        while self.running:
            try:
                # Collect stock data
                for symbol in self.stock_symbols:
                    try:
                        real_time_data = await self.alpaca_connector.get_real_time_data(symbol)
                        if real_time_data:
                            # Process and store real-time data
                            processed_data = self.data_processor.process_real_time(real_time_data)
                            await self.timescale_db.store_real_time_data(processed_data)
                    except Exception as e:
                        data_logger.error(f"Error collecting real-time data for {symbol}: {e}")
                
                # Collect crypto data
                for symbol in self.crypto_symbols:
                    try:
                        ticker = await self.binance_connector.get_ticker(symbol)
                        if ticker:
                            processed_data = self.data_processor.process_crypto_ticker(ticker)
                            await self.timescale_db.store_real_time_data(processed_data)
                    except Exception as e:
                        data_logger.error(f"Error collecting crypto data for {symbol}: {e}")
                
                await asyncio.sleep(5)  # Collect data every 5 seconds
                
            except Exception as e:
                data_logger.error(f"Error in real-time data collection: {e}")
                await asyncio.sleep(10)
    
    async def update_historical_data(self):
        """Update historical data periodically"""
        while self.running:
            try:
                data_logger.info("Updating historical data...")
                
                # Update stock historical data
                for symbol in self.stock_symbols:
                    try:
                        historical_data = await self.alpaca_connector.get_historical_data(
                            symbol, '1D', limit=1000
                        )
                        if not historical_data.empty:
                            # Process and store historical data
                            processed_data = self.data_processor.clean_and_validate_data(historical_data)
                            processed_data = self.data_processor.calculate_features(processed_data)
                            await self.timescale_db.store_historical_data(processed_data)
                    except Exception as e:
                        data_logger.error(f"Error updating historical data for {symbol}: {e}")
                
                # Update crypto historical data
                for symbol in self.crypto_symbols:
                    try:
                        historical_data = await self.binance_connector.get_historical_data(
                            symbol, '1d', limit=1000
                        )
                        if not historical_data.empty:
                            processed_data = self.data_processor.clean_and_validate_data(historical_data)
                            processed_data = self.data_processor.calculate_features(processed_data)
                            await self.timescale_db.store_historical_data(processed_data)
                    except Exception as e:
                        data_logger.error(f"Error updating crypto historical data for {symbol}: {e}")
                
                # Wait 1 hour before next update
                await asyncio.sleep(3600)
                
            except Exception as e:
                data_logger.error(f"Error in historical data update: {e}")
                await asyncio.sleep(600)  # Wait 10 minutes before retry
    
    async def process_data_stream(self):
        """Process incoming data stream"""
        while self.running:
            try:
                # This would process real-time data streams
                # For now, it's a placeholder for more complex processing
                await asyncio.sleep(1)
            except Exception as e:
                data_logger.error(f"Error in data stream processing: {e}")
                await asyncio.sleep(5)

async def main():
    """Main function to run the data pipeline"""
    pipeline = DataPipeline()
    try:
        await pipeline.start()
    except KeyboardInterrupt:
        data_logger.info("Received interrupt signal, shutting down...")
        await pipeline.stop()
    except Exception as e:
        data_logger.error(f"Unexpected error: {e}")
        await pipeline.stop()

if __name__ == "__main__":
    asyncio.run(main())