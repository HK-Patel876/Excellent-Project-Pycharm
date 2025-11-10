import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import Charts from './components/Charts';
import Positions from './components/Positions';
import Orders from './components/Orders';
import Logs from './components/Logs';
import Navigation from './components/Navigation';
import { SystemProvider } from './contexts/SystemContext';
import './styles/App.css';

function App() {
  return (
    <SystemProvider>
      <Router>
        <div className="App">
          <Navigation />
          <div className="main-content">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/charts" element={<Charts />} />
              <Route path="/positions" element={<Positions />} />
              <Route path="/orders" element={<Orders />} />
              <Route path="/logs" element={<Logs />} />
            </Routes>
          </div>
        </div>
      </Router>
    </SystemProvider>
  );
}

export default App;