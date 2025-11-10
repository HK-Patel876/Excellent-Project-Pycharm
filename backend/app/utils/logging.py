import logging
import sys
from datetime import datetime
import json
from typing import Dict, Any

def setup_logging():
    """Setup comprehensive logging configuration"""
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # File handler
    file_handler = logging.FileHandler('trading_system.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Error file handler
    error_handler = logging.FileHandler('trading_errors.log')
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # Configure root logger
    logging.basicConfig(
        level=logging.INFO,
        handlers=[console_handler, file_handler, error_handler]
    )
    
    # Set specific levels for noisy libraries
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('ccxt').setLevel(logging.INFO)

class TradingLogger:
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.system_logs = []
    
    def info(self, message: str, extra_data: Dict[str, Any] = None):
        self.logger.info(message, extra=extra_data)
        self._save_to_system_log('info', message, extra_data)
    
    def warning(self, message: str, extra_data: Dict[str, Any] = None):
        self.logger.warning(message, extra=extra_data)
        self._save_to_system_log('warning', message, extra_data)
    
    def error(self, message: str, extra_data: Dict[str, Any] = None):
        self.logger.error(message, extra=extra_data)
        self._save_to_system_log('error', message, extra_data)
    
    def debug(self, message: str, extra_data: Dict[str, Any] = None):
        self.logger.debug(message, extra=extra_data)
        self._save_to_system_log('debug', message, extra_data)
    
    def _save_to_system_log(self, level: str, message: str, extra_data: Dict[str, Any] = None):
        """Save log to system logs (could be saved to database)"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': level,
            'message': message,
            'extra_data': extra_data or {}
        }
        self.system_logs.append(log_entry)
        
        # Keep only last 1000 logs in memory
        if len(self.system_logs) > 1000:
            self.system_logs = self.system_logs[-1000:]

# Create module-specific loggers
data_logger = TradingLogger('data')
trading_logger = TradingLogger('trading')
ai_logger = TradingLogger('ai')
system_logger = TradingLogger('system')