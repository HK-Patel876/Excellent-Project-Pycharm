import pandas as pd
from typing import Dict, List, Optional
import asyncio
try:
    import aiohttp
except Exception:
    aiohttp = None
from datetime import datetime, timedelta

# alpaca_trade_api is optional for local development; provide a lightweight
# fallback so imports don't fail when the package isn't installed.
try:
    import alpaca_trade_api as tradeapi  # type: ignore
    HAS_ALPACA = True
except Exception:
    tradeapi = None
    HAS_ALPACA = False


class _DummyAlpacaREST:
    def __init__(self, api_key=None, secret_key=None, base_url=None):
        self._api_key = api_key
        self._secret = secret_key
        self._base = base_url

    def get_bars(self, symbol, timeframe, start=None, end=None):
        # Return an object with .df attribute similar to alpaca's API
        return type('R', (), {'df': pd.DataFrame()})

    def submit_order(self, *args, **kwargs):
        return type('O', (), {'id': None, 'symbol': kwargs.get('symbol'), 'status': 'rejected', 'filled_qty': 0, 'filled_avg_price': None})

    def get_account(self):
        return type('A', (), {'buying_power': 0, 'cash': 0, 'portfolio_value': 0, 'day_trade_count': 0})


class AlpacaConnector:
    def __init__(self, api_key: str = None, secret_key: str = None, base_url: str = None):
        # If alpaca_trade_api is installed, try to create a REST client.
        # If credentials are missing or construction fails (e.g., in tests),
        # fall back to the dummy implementation to avoid raising on import.
        if HAS_ALPACA:
            try:
                self.api = tradeapi.REST(api_key, secret_key, base_url)
            except Exception:
                # Fall back to dummy when keys are not present or construction fails
                self.api = _DummyAlpacaREST(api_key, secret_key, base_url)
        else:
            self.api = _DummyAlpacaREST(api_key, secret_key, base_url)
        self.session = None
        
    async def get_historical_data(
        self, 
        symbol: str, 
        timeframe: str, 
        start: datetime, 
        end: datetime
    ) -> pd.DataFrame:
        """Get historical data from Alpaca"""
        try:
            # Convert timeframe to Alpaca format
            timeframe_map = {
                '1m': '1Min',
                '5m': '5Min',
                '15m': '15Min',
                '1h': '1Hour',
                '1D': '1Day'
            }
            
            alpaca_timeframe = timeframe_map.get(timeframe, '1Day')
            
            # Fetch data
            bars = self.api.get_bars(
                symbol,
                alpaca_timeframe,
                start=start.isoformat(),
                end=end.isoformat()
            ).df
            
            # Reset index to get timestamp as column
            bars = bars.reset_index()
            bars.rename(columns={'timestamp': 'datetime'}, inplace=True)
            
            return bars
            
        except Exception as e:
            print(f"Error fetching historical data from Alpaca: {e}")
            return pd.DataFrame()
    
    async def get_real_time_data(self, symbols: List[str]) -> Dict:
        """Get real-time data via WebSocket"""
        # Alpaca WebSocket implementation
        async def handle_data(data):
            # Process real-time data
            print(f"Real-time data: {data}")
            
        async def start_websocket():
            self.session = aiohttp.ClientSession()
            # WebSocket connection logic here
            # This is a simplified version
            pass
            
        asyncio.create_task(start_websocket())
        
    async def place_order(self, symbol: str, qty: int, side: str, order_type: str, **kwargs) -> Dict:
        """Place an order via Alpaca"""
        try:
            order = self.api.submit_order(
                symbol=symbol,
                qty=qty,
                side=side,
                type=order_type,
                **kwargs
            )
            
            return {
                'id': order.id,
                'symbol': order.symbol,
                'status': order.status,
                'filled_qty': order.filled_qty,
                'filled_avg_price': order.filled_avg_price
            }
        except Exception as e:
            print(f"Error placing order with Alpaca: {e}")
            return {}
    
    async def get_account_info(self) -> Dict:
        """Get account information"""
        try:
            account = self.api.get_account()
            return {
                'buying_power': account.buying_power,
                'cash': account.cash,
                'portfolio_value': account.portfolio_value,
                'day_trade_count': account.day_trade_count
            }
        except Exception as e:
            print(f"Error getting account info from Alpaca: {e}")
            return {}