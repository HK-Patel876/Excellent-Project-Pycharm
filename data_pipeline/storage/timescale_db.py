try:
    import asyncpg
    HAS_ASYNCPG = True
except Exception:
    asyncpg = None
    HAS_ASYNCPG = False
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import logging
import numpy as np

class TimescaleDB:
    """TimescaleDB storage handler for time-series data"""
    
    def __init__(self):
        self.connection = None
        self.logger = logging.getLogger(__name__)
    
    async def connect(self, connection_string: str = None):
        """Connect to TimescaleDB"""
        try:
            if connection_string is None:
                connection_string = "postgresql://trading_user:trading_password@localhost:5432/trading_db"
            
            self.connection = await asyncpg.connect(connection_string)
            self.logger.info("Connected to TimescaleDB successfully")
            
            # Ensure required tables exist
            await self._create_tables()
            
        except Exception as e:
            self.logger.error(f"Failed to connect to TimescaleDB: {e}")
            raise
    
    async def _create_tables(self):
        """Create required tables if they don't exist"""
        try:
            # Market data table (hypertable)
            await self.connection.execute('''
                CREATE TABLE IF NOT EXISTS market_data (
                    time TIMESTAMPTZ NOT NULL,
                    symbol TEXT NOT NULL,
                    open DOUBLE PRECISION,
                    high DOUBLE PRECISION,
                    low DOUBLE PRECISION,
                    close DOUBLE PRECISION,
                    volume DOUBLE PRECISION,
                    timeframe TEXT,
                    rsi DOUBLE PRECISION,
                    macd DOUBLE PRECISION,
                    macd_signal DOUBLE PRECISION,
                    macd_hist DOUBLE PRECISION,
                    bb_upper DOUBLE PRECISION,
                    bb_middle DOUBLE PRECISION,
                    bb_lower DOUBLE PRECISION,
                    sma_20 DOUBLE PRECISION,
                    sma_50 DOUBLE PRECISION,
                    ema_12 DOUBLE PRECISION,
                    ema_26 DOUBLE PRECISION,
                    atr DOUBLE PRECISION,
                    volatility DOUBLE PRECISION
                );
                
                SELECT create_hypertable('market_data', 'time', if_not_exists => TRUE);
                
                CREATE INDEX IF NOT EXISTS idx_market_data_symbol_time 
                ON market_data (symbol, time DESC);
            ''')
            
            # Real-time data table
            await self.connection.execute('''
                CREATE TABLE IF NOT EXISTS real_time_data (
                    time TIMESTAMPTZ NOT NULL,
                    symbol TEXT NOT NULL,
                    price DOUBLE PRECISION,
                    volume DOUBLE PRECISION,
                    bid DOUBLE PRECISION,
                    ask DOUBLE PRECISION,
                    spread DOUBLE PRECISION,
                    exchange TEXT
                );
                
                SELECT create_hypertable('real_time_data', 'time', if_not_exists => TRUE);
            ''')
            
            # AI predictions table
            await self.connection.execute('''
                CREATE TABLE IF NOT EXISTS ai_predictions (
                    time TIMESTAMPTZ NOT NULL,
                    symbol TEXT NOT NULL,
                    model_type TEXT,
                    prediction DOUBLE PRECISION,
                    confidence DOUBLE PRECISION,
                    features JSONB,
                    actual_result DOUBLE PRECISION
                );
                
                SELECT create_hypertable('ai_predictions', 'time', if_not_exists => TRUE);
            ''')
            
            # Trading signals table
            await self.connection.execute('''
                CREATE TABLE IF NOT EXISTS trading_signals (
                    time TIMESTAMPTZ NOT NULL,
                    symbol TEXT NOT NULL,
                    signal_type TEXT,
                    action TEXT,
                    confidence DOUBLE PRECISION,
                    price DOUBLE PRECISION,
                    reason TEXT
                );
                
                SELECT create_hypertable('trading_signals', 'time', if_not_exists => TRUE);
            ''')
            
            self.logger.info("TimescaleDB tables created/verified successfully")
            
        except Exception as e:
            self.logger.error(f"Error creating tables: {e}")
            raise
    
    async def store_historical_data(self, data: pd.DataFrame):
        """Store historical market data"""
        if data.empty:
            return
        
        try:
            # Convert DataFrame to list of tuples for batch insert
            records = []
            for _, row in data.iterrows():
                record = (
                    row.get('timestamp', datetime.utcnow()),
                    row.get('symbol', 'UNKNOWN'),
                    row.get('open'),
                    row.get('high'),
                    row.get('low'),
                    row.get('close'),
                    row.get('volume'),
                    row.get('timeframe', '1D'),
                    row.get('rsi'),
                    row.get('macd'),
                    row.get('macd_signal'),
                    row.get('macd_hist'),
                    row.get('bb_upper'),
                    row.get('bb_middle'),
                    row.get('bb_lower'),
                    row.get('sma_20'),
                    row.get('sma_50'),
                    row.get('ema_12'),
                    row.get('ema_26'),
                    row.get('atr'),
                    row.get('volatility')
                )
                records.append(record)
            
            # Batch insert
            await self.connection.executemany('''
                INSERT INTO market_data (
                    time, symbol, open, high, low, close, volume, timeframe,
                    rsi, macd, macd_signal, macd_hist, bb_upper, bb_middle, bb_lower,
                    sma_20, sma_50, ema_12, ema_26, atr, volatility
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21)
                ON CONFLICT (time, symbol) DO UPDATE SET
                    open = EXCLUDED.open,
                    high = EXCLUDED.high,
                    low = EXCLUDED.low,
                    close = EXCLUDED.close,
                    volume = EXCLUDED.volume
            ''', records)
            
            self.logger.info(f"Stored {len(records)} historical data records")
            
        except Exception as e:
            self.logger.error(f"Error storing historical data: {e}")
    
    async def store_real_time_data(self, data: Dict):
        """Store real-time market data"""
        try:
            await self.connection.execute('''
                INSERT INTO real_time_data (time, symbol, price, volume, bid, ask, spread, exchange)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ''', (
                data.get('timestamp', datetime.utcnow()),
                data.get('symbol'),
                data.get('price'),
                data.get('volume'),
                data.get('bid'),
                data.get('ask'),
                data.get('spread', data.get('ask', 0) - data.get('bid', 0)),
                data.get('exchange')
            ))
            
        except Exception as e:
            self.logger.error(f"Error storing real-time data: {e}")
    
    async def get_historical_data(
        self, 
        symbol: str, 
        start_time: datetime, 
        end_time: datetime,
        timeframe: str = None,
        limit: int = 1000
    ) -> pd.DataFrame:
        """Retrieve historical data for a symbol"""
        try:
            query = '''
                SELECT * FROM market_data 
                WHERE symbol = $1 AND time BETWEEN $2 AND $3
            '''
            params = [symbol, start_time, end_time]
            
            if timeframe:
                query += ' AND timeframe = $4'
                params.append(timeframe)
            
            query += ' ORDER BY time ASC'
            
            if limit:
                query += f' LIMIT {limit}'
            
            records = await self.connection.fetch(query, *params)
            
            # Convert to DataFrame
            if records:
                df = pd.DataFrame(records, columns=[
                    'time', 'symbol', 'open', 'high', 'low', 'close', 'volume', 'timeframe',
                    'rsi', 'macd', 'macd_signal', 'macd_hist', 'bb_upper', 'bb_middle', 
                    'bb_lower', 'sma_20', 'sma_50', 'ema_12', 'ema_26', 'atr', 'volatility'
                ])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Error retrieving historical data for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_latest_data(self, symbol: str, timeframe: str = None) -> Optional[Dict]:
        """Get the latest data point for a symbol"""
        try:
            query = '''
                SELECT * FROM market_data 
                WHERE symbol = $1
            '''
            params = [symbol]
            
            if timeframe:
                query += ' AND timeframe = $2'
                params.append(timeframe)
            
            query += ' ORDER BY time DESC LIMIT 1'
            
            record = await self.connection.fetchrow(query, *params)
            
            if record:
                return dict(record)
            else:
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting latest data for {symbol}: {e}")
            return None
    
    async def get_multiple_symbols_data(
        self, 
        symbols: List[str], 
        start_time: datetime, 
        end_time: datetime,
        timeframe: str = None
    ) -> Dict[str, pd.DataFrame]:
        """Get historical data for multiple symbols"""
        result = {}
        for symbol in symbols:
            data = await self.get_historical_data(symbol, start_time, end_time, timeframe)
            if not data.empty:
                result[symbol] = data
        return result
    
    async def store_ai_prediction(self, prediction_data: Dict):
        """Store AI prediction results"""
        try:
            await self.connection.execute('''
                INSERT INTO ai_predictions (time, symbol, model_type, prediction, confidence, features, actual_result)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            ''', (
                prediction_data.get('timestamp', datetime.utcnow()),
                prediction_data.get('symbol'),
                prediction_data.get('model_type'),
                prediction_data.get('prediction'),
                prediction_data.get('confidence'),
                prediction_data.get('features'),
                prediction_data.get('actual_result')
            ))
            
        except Exception as e:
            self.logger.error(f"Error storing AI prediction: {e}")
    
    async def store_trading_signal(self, signal_data: Dict):
        """Store trading signals"""
        try:
            await self.connection.execute('''
                INSERT INTO trading_signals (time, symbol, signal_type, action, confidence, price, reason)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
            ''', (
                signal_data.get('timestamp', datetime.utcnow()),
                signal_data.get('symbol'),
                signal_data.get('signal_type'),
                signal_data.get('action'),
                signal_data.get('confidence'),
                signal_data.get('price'),
                signal_data.get('reason')
            ))
            
        except Exception as e:
            self.logger.error(f"Error storing trading signal: {e}")
    
    async def get_ai_predictions(
        self, 
        symbol: str, 
        start_time: datetime, 
        end_time: datetime,
        model_type: str = None
    ) -> pd.DataFrame:
        """Retrieve AI predictions for analysis"""
        try:
            query = '''
                SELECT * FROM ai_predictions 
                WHERE symbol = $1 AND time BETWEEN $2 AND $3
            '''
            params = [symbol, start_time, end_time]
            
            if model_type:
                query += ' AND model_type = $4'
                params.append(model_type)
            
            query += ' ORDER BY time ASC'
            
            records = await self.connection.fetch(query, *params)
            
            if records:
                df = pd.DataFrame(records, columns=[
                    'time', 'symbol', 'model_type', 'prediction', 'confidence', 
                    'features', 'actual_result'
                ])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Error retrieving AI predictions for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_trading_signals(
        self, 
        symbol: str = None,
        start_time: datetime = None,
        end_time: datetime = None,
        signal_type: str = None
    ) -> pd.DataFrame:
        """Retrieve trading signals"""
        try:
            query = 'SELECT * FROM trading_signals WHERE 1=1'
            params = []
            param_count = 0
            
            if symbol:
                param_count += 1
                query += f' AND symbol = ${param_count}'
                params.append(symbol)
            
            if start_time:
                param_count += 1
                query += f' AND time >= ${param_count}'
                params.append(start_time)
            
            if end_time:
                param_count += 1
                query += f' AND time <= ${param_count}'
                params.append(end_time)
            
            if signal_type:
                param_count += 1
                query += f' AND signal_type = ${param_count}'
                params.append(signal_type)
            
            query += ' ORDER BY time DESC LIMIT 1000'
            
            records = await self.connection.fetch(query, *params)
            
            if records:
                df = pd.DataFrame(records, columns=[
                    'time', 'symbol', 'signal_type', 'action', 'confidence', 'price', 'reason'
                ])
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            self.logger.error(f"Error retrieving trading signals: {e}")
            return pd.DataFrame()
    
    async def calculate_technical_metrics(self, symbol: str, period: int = 30) -> Dict:
        """Calculate technical metrics for a symbol"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=period)
            
            data = await self.get_historical_data(symbol, start_time, end_time, limit=period)
            
            if data.empty:
                return {}
            
            # Calculate additional metrics
            closes = data['close'].values
            volumes = data['volume'].values
            
            metrics = {
                'symbol': symbol,
                'period': period,
                'current_price': closes[-1],
                'price_change_1d': (closes[-1] - closes[-2]) / closes[-2] * 100 if len(closes) > 1 else 0,
                'price_change_7d': (closes[-1] - closes[-7]) / closes[-7] * 100 if len(closes) > 7 else 0,
                'price_change_30d': (closes[-1] - closes[0]) / closes[0] * 100,
                'avg_volume': np.mean(volumes),
                'volatility': np.std(closes) / np.mean(closes) * 100,
                'high_30d': np.max(closes),
                'low_30d': np.min(closes),
                'rsi_current': data['rsi'].iloc[-1] if 'rsi' in data.columns else None,
                'macd_current': data['macd'].iloc[-1] if 'macd' in data.columns else None
            }
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error calculating technical metrics for {symbol}: {e}")
            return {}
    
    async def get_data_summary(self, symbol: str) -> Dict:
        """Get data summary for a symbol"""
        try:
            # Get date range
            date_range = await self.connection.fetchrow('''
                SELECT MIN(time) as start_date, MAX(time) as end_date, COUNT(*) as total_records
                FROM market_data WHERE symbol = $1
            ''', symbol)
            
            # Get latest data
            latest_data = await self.get_latest_data(symbol)
            
            # Calculate basic stats
            stats = await self.connection.fetchrow('''
                SELECT 
                    AVG(close) as avg_price,
                    STDDEV(close) as price_stddev,
                    AVG(volume) as avg_volume,
                    MAX(high) as all_time_high,
                    MIN(low) as all_time_low
                FROM market_data 
                WHERE symbol = $1
            ''', symbol)
            
            summary = {
                'symbol': symbol,
                'date_range': {
                    'start': date_range['start_date'],
                    'end': date_range['end_date'],
                    'total_records': date_range['total_records']
                },
                'latest_data': latest_data,
                'statistics': dict(stats) if stats else {}
            }
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error getting data summary for {symbol}: {e}")
            return {}
    
    async def cleanup_old_data(self, older_than_days: int = 365):
        """Clean up data older than specified days"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=older_than_days)
            
            # Delete old market data
            market_deleted = await self.connection.execute('''
                DELETE FROM market_data WHERE time < $1
            ''', cutoff_date)
            
            # Delete old real-time data
            realtime_deleted = await self.connection.execute('''
                DELETE FROM real_time_data WHERE time < $1
            ''', cutoff_date)
            
            self.logger.info(f"Cleaned up data older than {older_than_days} days: "
                           f"market_data: {market_deleted}, real_time_data: {realtime_deleted}")
            
            return {
                'market_data_deleted': market_deleted,
                'real_time_data_deleted': realtime_deleted
            }
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old data: {e}")
            return {}
    
    async def get_database_stats(self) -> Dict:
        """Get database statistics"""
        try:
            # Table sizes
            stats = await self.connection.fetch('''
                SELECT 
                    table_name,
                    pg_size_pretty(pg_total_relation_size(quote_ident(table_name))) as size,
                    (SELECT COUNT(*) FROM market_data) as market_data_count,
                    (SELECT COUNT(*) FROM real_time_data) as realtime_data_count,
                    (SELECT COUNT(*) FROM ai_predictions) as predictions_count,
                    (SELECT COUNT(*) FROM trading_signals) as signals_count
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('market_data', 'real_time_data', 'ai_predictions', 'trading_signals')
            ''')
            
            # Recent data counts
            recent_counts = await self.connection.fetchrow('''
                SELECT 
                    COUNT(*) as total_market_data,
                    COUNT(DISTINCT symbol) as unique_symbols,
                    MAX(time) as latest_data_point
                FROM market_data
            ''')
            
            return {
                'table_sizes': [dict(stat) for stat in stats],
                'recent_counts': dict(recent_counts) if recent_counts else {},
                'connection_info': {
                    'connected': self.connection is not None,
                    'database': self.connection._connection._database if self.connection else None
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error getting database stats: {e}")
            return {}
    
    async def close(self):
        """Close database connection"""
        if self.connection:
            await self.connection.close()
            self.logger.info("TimescaleDB connection closed")
    
    async def __aenter__(self):
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()


if not HAS_ASYNCPG:
    # If asyncpg is not installed we override TimescaleDB with a noop fallback
    class TimescaleDB:
        def __init__(self):
            import logging
            self.connection = None
            self.logger = logging.getLogger(__name__)

        async def connect(self, connection_string: str = None):
            self.logger.warning("asyncpg not installed; TimescaleDB is a no-op fallback")

        async def _create_tables(self):
            return

        async def store_historical_data(self, data: pd.DataFrame):
            return

        async def store_real_time_data(self, data: Dict):
            return

        async def get_historical_data(self, symbol: str, start_time: datetime, end_time: datetime, timeframe: str = None, limit: int = 1000) -> pd.DataFrame:
            return pd.DataFrame()

        async def get_latest_data(self, symbol: str, timeframe: str = None) -> Optional[Dict]:
            return None

        async def get_multiple_symbols_data(self, symbols: List[str], start_time: datetime, end_time: datetime, timeframe: str = None) -> Dict[str, pd.DataFrame]:
            return {}

        async def store_ai_prediction(self, prediction_data: Dict):
            return

        async def store_trading_signal(self, signal_data: Dict):
            return

        async def get_ai_predictions(self, symbol: str, start_time: datetime, end_time: datetime, model_type: str = None) -> pd.DataFrame:
            return pd.DataFrame()

        async def get_trading_signals(self, symbol: str = None, start_time: datetime = None, end_time: datetime = None, signal_type: str = None) -> pd.DataFrame:
            return pd.DataFrame()

        async def calculate_technical_metrics(self, symbol: str, period: int = 30) -> Dict:
            return {}

        async def get_data_summary(self, symbol: str) -> Dict:
            return {}

        async def cleanup_old_data(self, older_than_days: int = 365):
            return {}

        async def get_database_stats(self) -> Dict:
            return {}

        async def close(self):
            return

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            return