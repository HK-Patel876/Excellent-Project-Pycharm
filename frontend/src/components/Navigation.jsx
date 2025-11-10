import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Navigation.css';

const Navigation = () => {
  const location = useLocation();

  return (
    <nav className="navigation">
      <div className="nav-brand">
        <h2>AI Trading System</h2>
      </div>
      <ul className="nav-links">
        <li>
          <Link 
            to="/" 
            className={location.pathname === '/' ? 'active' : ''}
          >
            Dashboard
          </Link>
        </li>
        <li>
          <Link 
            to="/charts" 
            className={location.pathname === '/charts' ? 'active' : ''}
          >
            Charts
          </Link>
        </li>
        <li>
          <Link 
            to="/positions" 
            className={location.pathname === '/positions' ? 'active' : ''}
          >
            Positions
          </Link>
        </li>
        <li>
          <Link 
            to="/orders" 
            className={location.pathname === '/orders' ? 'active' : ''}
          >
            Orders
          </Link>
        </li>
        <li>
          <Link 
            to="/logs" 
            className={location.pathname === '/logs' ? 'active' : ''}
          >
            Logs
          </Link>
        </li>
      </ul>
      <div className="nav-status">
        <div className="status-indicator online"></div>
        <span>System Online</span>
      </div>
    </nav>
  );
};

export default Navigation;