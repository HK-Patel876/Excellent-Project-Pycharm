import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

// Request interceptor to add auth token if available
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// Data endpoints
export const fetchHistoricalData = async (symbol, timeframe = '1D', limit = 1000) => {
  const response = await api.get(`/api/data/historical/${symbol}`, {
    params: { timeframe, limit }
  });
  return response.data;
};

export const fetchRealTimeData = async (symbol) => {
  const response = await api.get(`/api/data/realtime/${symbol}`);
  return response.data;
};

export const fetchAvailableSymbols = async () => {
  const response = await api.get('/api/data/symbols');
  return response.data;
};

// Trading endpoints
export const placeOrder = async (orderData) => {
  const response = await api.post('/api/trading/order', orderData);
  return response.data;
};

export const fetchOrders = async (symbol = null, status = null, limit = 100) => {
  const response = await api.get('/api/trading/orders', {
    params: { symbol, status, limit }
  });
  return response.data;
};

export const fetchPositions = async () => {
  const response = await api.get('/api/positions');
  return response.data;
};

export const fetchPortfolio = async () => {
  const response = await api.get('/api/trading/portfolio');
  return response.data;
};

export const fetchAIDecision = async (symbol) => {
  const response = await api.post('/api/trading/ai-decision', { symbol });
  return response.data;
};

export const fetchSystemStatus = async () => {
  const response = await api.get('/api/status');
  return response.data;
};

export const fetchSystemLogs = async (limit = 100) => {
  const response = await api.get('/api/system/logs', { params: { limit } });
  return response.data;
};

export const startTrading = async () => {
  const response = await api.post('/api/system/start');
  return response.data;
};

export const stopTrading = async () => {
  const response = await api.post('/api/system/stop');
  return response.data;
};

export const fetchSystemConfig = async () => {
  const response = await api.get('/api/system/config');
  return response.data;
};

export const fetchPerformance = async () => {
  const response = await api.get('/api/data/performance');
  return response.data;
};

export default api;