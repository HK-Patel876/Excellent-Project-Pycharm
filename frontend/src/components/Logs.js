import React, { useState, useEffect, useContext } from 'react';
import { SystemContext } from '../contexts/SystemContext';

const Logs = () => {
  const { logs } = useContext(SystemContext);
  const [filterLevel, setFilterLevel] = useState('all');

  const filteredLogs = logs.filter(log => 
    filterLevel === 'all' || log.level === filterLevel
  );

  return (
    <div className="logs">
      <h1>System Logs</h1>
      
      <div className="log-controls">
        <select 
          value={filterLevel} 
          onChange={(e) => setFilterLevel(e.target.value)}
        >
          <option value="all">All Levels</option>
          <option value="info">Info</option>
          <option value="warning">Warning</option>
          <option value="error">Error</option>
        </select>
      </div>

      <div className="logs-list">
        {filteredLogs.length === 0 ? (
          <p>No logs available</p>
        ) : (
          filteredLogs.map((log, index) => (
            <div key={index} className={`log-item ${log.level}`}>
              <span className="log-time">
                {new Date(log.timestamp).toLocaleString()}
              </span>
              <span className={`log-level ${log.level}`}>
                {log.level.toUpperCase()}
              </span>
              <span className="log-component">{log.component}</span>
              <span className="log-message">{log.message}</span>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Logs;