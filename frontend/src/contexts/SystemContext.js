import React, { createContext, useContext, useState, useEffect } from 'react';

// Create the context
const SystemContext = createContext();

// Context provider component
export const SystemProvider = ({ children }) => {
  const [systemStatus, setSystemStatus] = useState({
    isRunning: false,
    lastUpdate: null,
    error: null,
    metrics: {}
  });

  const [strategies, setStrategies] = useState([]);
  const [selectedStrategy, setSelectedStrategy] = useState(null);

  // Mock function to start trading system
  const startSystem = async (strategyId) => {
    setSystemStatus(prev => ({
      ...prev,
      isRunning: true,
      lastUpdate: new Date().toISOString(),
      error: null
    }));
    
    // In a real app, this would call your backend API
    console.log(`Starting trading system with strategy: ${strategyId}`);
  };

  // Mock function to stop trading system
  const stopSystem = async () => {
    setSystemStatus(prev => ({
      ...prev,
      isRunning: false,
      lastUpdate: new Date().toISOString()
    }));
    
    // In a real app, this would call your backend API
    console.log('Stopping trading system');
  };

  // Load strategies (mock data)
  useEffect(() => {
    // Mock strategies data
    const mockStrategies = [
      { id: 1, name: 'Mean Reversion', description: 'Mean reversion strategy' },
      { id: 2, name: 'Momentum', description: 'Momentum trading strategy' },
      { id: 3, name: 'ML Predictor', description: 'Machine learning based prediction' }
    ];
    setStrategies(mockStrategies);
  }, []);

  const value = {
    systemStatus,
    strategies,
    selectedStrategy,
    setSelectedStrategy,
    startSystem,
    stopSystem,
    refreshStatus: () => {
      // Mock refresh function
      setSystemStatus(prev => ({
        ...prev,
        lastUpdate: new Date().toISOString()
      }));
    }
  };

  return (
    <SystemContext.Provider value={value}>
      {children}
    </SystemContext.Provider>
  );
};

// Custom hook to use the system context
export const useSystem = () => {
  const context = useContext(SystemContext);
  if (!context) {
    throw new Error('useSystem must be used within a SystemProvider');
  }
  return context;
};

// Export SystemContext as both default and named export
export default SystemContext;
export { SystemContext };