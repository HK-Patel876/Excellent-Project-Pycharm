import redis
import json
import pickle
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
import logging

class RedisDB:
    """Redis storage for caching and real-time data"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(host=host, port=port, db=db, decode_responses=False)
        self.logger = logging.getLogger(__name__)
    
    async def connect(self):
        """Test Redis connection"""
        try:
            self.redis_client.ping()
            self.logger.info("Connected to Redis successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}")
            return False
    
    def cache_data(self, key: str, data: Any, expire_seconds: int = 3600):
        """Cache data with expiration"""
        try:
            serialized_data = pickle.dumps(data)
            self.redis_client.setex(key, expire_seconds, serialized_data)
            return True
        except Exception as e:
            self.logger.error(f"Error caching data: {e}")
            return False
    
    def get_cached_data(self, key: str) -> Optional[Any]:
        """Retrieve cached data"""
        try:
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
            return None
        except Exception as e:
            self.logger.error(f"Error getting cached data: {e}")
            return None
    
    def store_real_time_price(self, symbol: str, price_data: Dict):
        """Store real-time price data"""
        try:
            key = f"price:{symbol}"
            price_data['timestamp'] = datetime.utcnow().isoformat()
            self.redis_client.setex(key, 60, json.dumps(price_data))  # 1 minute cache
        except Exception as e:
            self.logger.error(f"Error storing real-time price: {e}")
    
    def get_real_time_price(self, symbol: str) -> Optional[Dict]:
        """Get real-time price data"""
        try:
            key = f"price:{symbol}"
            data = self.redis_client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            self.logger.error(f"Error getting real-time price: {e}")
            return None
    
    def add_to_stream(self, stream_name: str, data: Dict):
        """Add data to Redis stream"""
        try:
            self.redis_client.xadd(stream_name, data)
        except Exception as e:
            self.logger.error(f"Error adding to stream {stream_name}: {e}")
    
    def get_stream_messages(self, stream_name: str, count: int = 10):
        """Get messages from Redis stream"""
        try:
            messages = self.redis_client.xrange(stream_name, count=count)
            return messages
        except Exception as e:
            self.logger.error(f"Error getting stream messages: {e}")
            return []
    
    def set_signal(self, symbol: str, signal: str, confidence: float):
        """Store AI trading signal"""
        try:
            key = f"signal:{symbol}"
            signal_data = {
                'symbol': symbol,
                'signal': signal,
                'confidence': confidence,
                'timestamp': datetime.utcnow().isoformat()
            }
            self.redis_client.setex(key, 300, json.dumps(signal_data))  # 5 minute cache
        except Exception as e:
            self.logger.error(f"Error setting signal: {e}")
    
    def get_signal(self, symbol: str) -> Optional[Dict]:
        """Get AI trading signal"""
        try:
            key = f"signal:{symbol}"
            data = self.redis_client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            self.logger.error(f"Error getting signal: {e}")
            return None
    
    def increment_counter(self, key: str, amount: int = 1) -> int:
        """Increment counter"""
        try:
            return self.redis_client.incrby(key, amount)
        except Exception as e:
            self.logger.error(f"Error incrementing counter: {e}")
            return 0
    
    def get_counter(self, key: str) -> int:
        """Get counter value"""
        try:
            value = self.redis_client.get(key)
            return int(value) if value else 0
        except Exception as e:
            self.logger.error(f"Error getting counter: {e}")
            return 0