import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime

try:
    import ccxt  # type: ignore
    HAS_CCXT = True
except Exception:
    ccxt = None
    HAS_CCXT = False


class _DummyExchange:
    def __init__(self, config=None):
        self.config = config or {}

    def fetch_ohlcv(self, symbol, timeframe, since=None, limit=1000):
        return []

    def fetch_ticker(self, symbol):
        return {'last': 0.0, 'bid': 0.0, 'ask': 0.0, 'baseVolume': 0}

    def create_order(self, symbol, type, side, amount, price=None):
        return {'id': None, 'symbol': symbol, 'status': 'rejected', 'filled': 0, 'remaining': amount}


class BinanceConnector:
    def __init__(self, api_key: str = None, secret_key: str = None):
        if HAS_CCXT:
            self.exchange = ccxt.binance({
                'apiKey': api_key,
                'secret': secret_key,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'future',
                }
            })
        else:
            self.exchange = _DummyExchange()
    
    async def get_historical_data(
        self, 
        symbol: str, 
        timeframe: str, 
        since: Optional[datetime] = None,
        limit: int = 1000
    ) -> pd.DataFrame:
        """Get historical data from Binance"""
        try:
            # Convert datetime to milliseconds timestamp
            if since:
                since_timestamp = int(since.timestamp() * 1000)
            else:
                since_timestamp = None
                
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since_timestamp, limit)
            
            df = pd.DataFrame(ohlcv, columns=['datetime', 'open', 'high', 'low', 'close', 'volume'])
            df['datetime'] = pd.to_datetime(df['datetime'], unit='ms')
            
            return df
            
        except Exception as e:
            print(f"Error fetching historical data from Binance: {e}")
            return pd.DataFrame()
    
    async def get_real_time_data(self, symbols: List[str]) -> Dict:
        """Get real-time data via WebSocket"""
        # CCXT doesn't support WebSocket directly in async manner, so we might use another library
        # For now, we'll use polling
        try:
            data = {}
            for symbol in symbols:
                ticker = self.exchange.fetch_ticker(symbol)
                data[symbol] = {
                    'symbol': symbol,
                    'last': ticker['last'],
                    'bid': ticker['bid'],
                    'ask': ticker['ask'],
                    'volume': ticker['baseVolume']
                }
            return data
        except Exception as e:
            print(f"Error fetching real-time data from Binance: {e}")
            return {}
    
    async def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None) -> Dict:
        """Place an order on Binance"""
        try:
            order = self.exchange.create_order(
                symbol=symbol,
                type=order_type,
                side=side,
                amount=quantity,
                price=price
            )
            
            return {
                'id': order['id'],
                'symbol': order['symbol'],
                'status': order['status'],
                'filled': order['filled'],
                'remaining': order['remaining']
            }
        except Exception as e:
            print(f"Error placing order on Binance: {e}")
            return {}