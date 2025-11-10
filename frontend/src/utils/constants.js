// Trading constants
export const ORDER_TYPES = {
  MARKET: 'market',
  LIMIT: 'limit',
  STOP: 'stop'
};

export const ORDER_SIDES = {
  BUY: 'buy',
  SELL: 'sell'
};

export const ORDER_STATUS = {
  PENDING: 'pending',
  FILLED: 'filled',
  CANCELLED: 'cancelled',
  REJECTED: 'rejected'
};

export const TIME_FRAMES = {
  '1m': '1 Minute',
  '5m': '5 Minutes',
  '15m': '15 Minutes',
  '1h': '1 Hour',
  '4h': '4 Hours',
  '1D': '1 Day',
  '1W': '1 Week'
};

export const SYMBOLS = {
  STOCKS: [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',
    'META', 'NVDA', 'NFLX', 'AMD', 'INTC'
  ],
  CRYPTO: [
    'BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'DOT/USDT',
    'SOL/USDT', 'XRP/USDT', 'DOGE/USDT', 'MATIC/USDT'
  ]
};

// AI Model types
export const AI_MODELS = {
  LSTM: 'lstm',
  TRANSFORMER: 'transformer',
  RL: 'rl',
  ENSEMBLE: 'ensemble'
};

// Risk management constants
export const RISK_LIMITS = {
  MAX_POSITION_SIZE: 0.1, // 10% of portfolio
  MAX_DAILY_LOSS: 0.02,   // 2% max daily loss
  STOP_LOSS_PCT: 0.02,    // 2% stop loss
  TAKE_PROFIT_PCT: 0.04   // 4% take profit
};

// Chart configuration
export const CHART_CONFIG = {
  DEFAULT_TIMEFRAME: '1D',
  DEFAULT_SYMBOL: 'AAPL',
  CANDLE_COLORS: {
    up: '#26a69a',
    down: '#ef5350',
    borderUp: '#26a69a',
    borderDown: '#ef5350',
    wickUp: '#26a69a',
    wickDown: '#ef5350'
  }
};

// API endpoints
export const API_ENDPOINTS = {
  DATA: {
    HISTORICAL: '/data/historical',
    REALTIME: '/data/realtime',
    SYMBOLS: '/data/symbols'
  },
  TRADING: {
    ORDERS: '/trading/orders',
    POSITIONS: '/trading/positions',
    PORTFOLIO: '/trading/portfolio',
    PLACE_ORDER: '/trading/order'
  },
  SYSTEM: {
    STATUS: '/system/status',
    LOGS: '/system/logs',
    START: '/system/start',
    STOP: '/system/stop',
    CONFIG: '/system/config'
  }
};

// WebSocket events
export const WS_EVENTS = {
  CONNECTED: 'connected',
  DISCONNECTED: 'disconnected',
  PRICE_UPDATE: 'price_update',
  ORDER_UPDATE: 'order_update',
  POSITION_UPDATE: 'position_update',
  AI_SIGNAL: 'ai_signal',
  SYSTEM_STATUS: 'system_status'
};

// Local storage keys
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'auth_token',
  USER_PREFERENCES: 'user_preferences',
  CHART_SETTINGS: 'chart_settings'
};