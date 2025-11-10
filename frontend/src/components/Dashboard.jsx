import React, { useState, useEffect, useContext } from 'react';
import { SystemContext } from '../contexts/SystemContext';
import { fetchSystemStatus, fetchPerformance, fetchPositions } from '../services/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const Dashboard = () => {
  const { systemStatus, updateSystemStatus } = useContext(SystemContext);
  const [performanceData, setPerformanceData] = useState([]);
  const [currentPositions, setCurrentPositions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 10000); // Update every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [status, performance, positions] = await Promise.all([
        fetchSystemStatus(),
        fetchPerformance(),
        fetchPositions()
      ]);

      updateSystemStatus(status);
      setPerformanceData(performance);
      setCurrentPositions(positions);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="dashboard-loading">Loading dashboard data...</div>;
  }

  return (
    <div className="dashboard">
      <h1>AI Trading System Dashboard</h1>
      
      {/* Status Cards */}
      <div className="status-cards">
        <div className={`status-card ${systemStatus.status?.toLowerCase()}`}>
          <h3>System Status</h3>
          <p className="status-value">{systemStatus.status || 'Unknown'}</p>
          <p className="status-time">Last Update: {systemStatus.last_update}</p>
        </div>
        
        <div className="status-card">
          <h3>Total P&L</h3>
          <p className={`pnl-value ${systemStatus.total_pnl >= 0 ? 'positive' : 'negative'}`}>
            ${systemStatus.total_pnl?.toFixed(2) || '0.00'}
          </p>
        </div>
        
        <div className="status-card">
          <h3>Active Positions</h3>
          <p className="positions-count">{currentPositions.length}</p>
        </div>

        <div className="status-card">
          <h3>AI Confidence</h3>
          <p className="confidence-value">
            {(systemStatus.ai_confidence * 100)?.toFixed(1) || '0'}%
          </p>
        </div>
      </div>

      {/* Performance Chart */}
      <div className="chart-section">
        <h2>Portfolio Performance</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="timestamp" />
            <YAxis />
            <Tooltip 
              formatter={(value) => [`$${value.toFixed(2)}`, 'Portfolio Value']}
              labelFormatter={(label) => `Time: ${new Date(label).toLocaleTimeString()}`}
            />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="portfolio_value" 
              stroke="#8884d8" 
              strokeWidth={2}
              dot={false}
              name="Portfolio Value"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Recent Positions */}
      <div className="positions-section">
        <h2>Current Positions</h2>
        {currentPositions.length === 0 ? (
          <p className="no-positions">No active positions</p>
        ) : (
          <div className="positions-grid">
            {currentPositions.map(position => (
              <div key={position.symbol} className="position-card">
                <div className="position-header">
                  <span className="symbol">{position.symbol}</span>
                  <span className={`side ${position.side}`}>{position.side}</span>
                </div>
                <div className="position-details">
                  <div className="detail">
                    <span>Quantity:</span>
                    <span>{position.quantity}</span>
                  </div>
                  <div className="detail">
                    <span>Entry Price:</span>
                    <span>${position.entry_price?.toFixed(2)}</span>
                  </div>
                  <div className="detail">
                    <span>Current Price:</span>
                    <span>${position.current_price?.toFixed(2)}</span>
                  </div>
                  <div className="detail">
                    <span>P&L:</span>
                    <span className={`pnl ${position.unrealized_pnl >= 0 ? 'positive' : 'negative'}`}>
                      ${position.unrealized_pnl?.toFixed(2)}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* AI Decisions Log */}
      <div className="decisions-section">
        <h2>Recent AI Decisions</h2>
        <div className="decisions-list">
          {systemStatus.recent_decisions?.map((decision, index) => (
            <div key={index} className="decision-item">
              <span className="decision-symbol">{decision.symbol}</span>
              <span className={`decision-action ${decision.action.toLowerCase()}`}>
                {decision.action}
              </span>
              <span className="decision-confidence">
                {(decision.confidence * 100).toFixed(1)}%
              </span>
              <span className="decision-time">
                {new Date(decision.timestamp).toLocaleTimeString()}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;