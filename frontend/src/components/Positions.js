import React, { useState, useEffect, useContext } from 'react';
import { SystemContext } from '../contexts/SystemContext';
import { fetchPositions } from '../services/api';

const Positions = () => {
  const { positions, setPositions } = useContext(SystemContext);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPositions();
    const interval = setInterval(loadPositions, 10000); // Update every 10 seconds
    return () => clearInterval(interval);
  }, []);

  const loadPositions = async () => {
    try {
      const positionsData = await fetchPositions();
      setPositions(positionsData.positions || []);
    } catch (error) {
      console.error('Error loading positions:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="positions-loading">Loading positions...</div>;
  }

  return (
    <div className="positions">
      <h1>Current Positions</h1>
      {positions.length === 0 ? (
        <p className="no-positions">No active positions</p>
      ) : (
        <table className="positions-table">
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Quantity</th>
              <th>Entry Price</th>
              <th>Current Price</th>
              <th>P&L</th>
              <th>Side</th>
            </tr>
          </thead>
          <tbody>
            {positions.map(position => (
              <tr key={position.symbol}>
                <td className="symbol">{position.symbol}</td>
                <td>{position.quantity}</td>
                <td>${position.entry_price?.toFixed(2)}</td>
                <td>${position.current_price?.toFixed(2)}</td>
                <td className={`pnl ${position.unrealized_pnl >= 0 ? 'positive' : 'negative'}`}>
                  ${position.unrealized_pnl?.toFixed(2)}
                </td>
                <td className={`side ${position.side}`}>{position.side}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
};

export default Positions;