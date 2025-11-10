import { TIME_FRAMES, ORDER_SIDES, ORDER_STATUS } from './constants';

// Format currency values
export const formatCurrency = (value, currency = 'USD') => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  }).format(value);
};

// Format percentage values
export const formatPercentage = (value, decimals = 2) => {
  return `${(value * 100).toFixed(decimals)}%`;
};

// Format large numbers
export const formatNumber = (value, decimals = 0) => {
  if (value >= 1000000) {
    return `${(value / 1000000).toFixed(decimals)}M`;
  } else if (value >= 1000) {
    return `${(value / 1000).toFixed(decimals)}K`;
  }
  return value.toFixed(decimals);
};

// Format date for display
export const formatDate = (date, includeTime = true) => {
  const options = {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  };

  if (includeTime) {
    options.hour = '2-digit';
    options.minute = '2-digit';
  }

  return new Date(date).toLocaleDateString('en-US', options);
};

// Calculate percentage change
export const calculatePercentageChange = (oldValue, newValue) => {
  if (oldValue === 0) return 0;
  return ((newValue - oldValue) / oldValue) * 100;
};

// Get color based on value (green for positive, red for negative)
export const getValueColor = (value) => {
  if (value > 0) return '#22c55e'; // green
  if (value < 0) return '#ef4444'; // red
  return '#6b7280'; // gray
};

// Validate symbol format
export const isValidSymbol = (symbol) => {
  const symbolRegex = /^[A-Z0-9./-]+$/;
  return symbolRegex.test(symbol);
};

// Get display name for order side
export const getOrderSideDisplay = (side) => {
  const sideMap = {
    [ORDER_SIDES.BUY]: 'Buy',
    [ORDER_SIDES.SELL]: 'Sell'
  };
  return sideMap[side] || side;
};

// Get display name for order status
export const getOrderStatusDisplay = (status) => {
  const statusMap = {
    [ORDER_STATUS.PENDING]: 'Pending',
    [ORDER_STATUS.FILLED]: 'Filled',
    [ORDER_STATUS.CANCELLED]: 'Cancelled',
    [ORDER_STATUS.REJECTED]: 'Rejected'
  };
  return statusMap[status] || status;
};

// Get display name for timeframe
export const getTimeframeDisplay = (timeframe) => {
  return TIME_FRAMES[timeframe] || timeframe;
};

// Calculate position P&L
export const calculatePositionPnl = (position) => {
  const { quantity, entry_price, current_price, side } = position;

  if (side === 'long') {
    return (current_price - entry_price) * quantity;
  } else if (side === 'short') {
    return (entry_price - current_price) * quantity;
  }

  return 0;
};

// Debounce function for performance
export const debounce = (func, wait) => {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
};

// Throttle function for performance
export const throttle = (func, limit) => {
  let inThrottle;
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args);
      inThrottle = true;
      setTimeout(() => inThrottle = false, limit);
    }
  };
};

// Generate unique ID
export const generateId = () => {
  return `id_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
};

// Safe number parsing
export const safeParseFloat = (value, defaultValue = 0) => {
  if (value === null || value === undefined || value === '') {
    return defaultValue;
  }
  const parsed = parseFloat(value);
  return isNaN(parsed) ? defaultValue : parsed;
};

// Safe number parsing for integers
export const safeParseInt = (value, defaultValue = 0) => {
  if (value === null || value === undefined || value === '') {
    return defaultValue;
  }
  const parsed = parseInt(value, 10);
  return isNaN(parsed) ? defaultValue : parsed;
};

// Capitalize first letter
export const capitalize = (str) => {
  if (!str) return '';
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
};

// Truncate text with ellipsis
export const truncateText = (text, maxLength = 50) => {
  if (!text || text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};