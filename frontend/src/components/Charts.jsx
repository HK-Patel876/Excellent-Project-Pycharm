import React, { useState, useEffect, useRef } from 'react';
import { createChart } from 'lightweight-charts';
import { fetchHistoricalData } from '../services/api';
import './Charts.css';

const Charts = () => {
  const chartContainerRef = useRef();
  const chartRef = useRef();
  const [symbol, setSymbol] = useState('AAPL');
  const [timeframe, setTimeframe] = useState('1D');
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadChartData();
  }, [symbol, timeframe]);

  useEffect(() => {
    if (chartData.length > 0) {
      initializeChart();
    }
  }, [chartData]);

  const loadChartData = async () => {
    try {
      setLoading(true);
      const data = await fetchHistoricalData(symbol, timeframe, 1000);
      setChartData(data);
    } catch (error) {
      console.error('Error loading chart data:', error);
    } finally {
      setLoading(false);
    }
  };

  const initializeChart = () => {
    if (!chartContainerRef.current) return;

    // Clean up existing chart
    if (chartRef.current) {
      chartRef.current.remove();
    }

    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: 500,
      layout: {
        backgroundColor: '#1a1a1a',
        textColor: '#d1d4dc',
      },
      grid: {
        vertLines: {
          color: '#2b2b43',
        },
        horzLines: {
          color: '#2b2b43',
        },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: '#485c7b',
      },
      timeScale: {
        borderColor: '#485c7b',
        timeVisible: true,
        secondsVisible: false,
      },
    });

    const candleSeries = chart.addCandlestickSeries({
      upColor: '#26a69a',
      downColor: '#ef5350',
      borderVisible: false,
      wickUpColor: '#26a69a',
      wickDownColor: '#ef5350',
    });

    candleSeries.setData(chartData);

    // Add volume series
    const volumeSeries = chart.addHistogramSeries({
      color: '#26a69a',
      priceFormat: {
        type: 'volume',
      },
      priceScaleId: '',
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    });

    const volumeData = chartData.map(item => ({
      time: item.time,
      value: item.volume,
      color: item.close >= item.open ? '#26a69a' : '#ef5350',
    }));
    volumeSeries.setData(volumeData);

    // Handle resize
    const handleResize = () => {
      chart.applyOptions({ width: chartContainerRef.current.clientWidth });
    };

    window.addEventListener('resize', handleResize);
    chartRef.current = chart;

    return () => {
      window.removeEventListener('resize', handleResize);
      if (chartRef.current) {
        chartRef.current.remove();
      }
    };
  };

  return (
    <div className="charts">
      <div className="charts-header">
        <h1>Market Charts</h1>
        <div className="chart-controls">
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            placeholder="Symbol (e.g., AAPL)"
            className="symbol-input"
          />
          <select 
            value={timeframe} 
            onChange={(e) => setTimeframe(e.target.value)}
            className="timeframe-select"
          >
            <option value="1m">1 Minute</option>
            <option value="5m">5 Minutes</option>
            <option value="15m">15 Minutes</option>
            <option value="1h">1 Hour</option>
            <option value="4h">4 Hours</option>
            <option value="1D">1 Day</option>
            <option value="1W">1 Week</option>
          </select>
          <button 
            onClick={loadChartData}
            disabled={loading}
            className="refresh-button"
          >
            {loading ? 'Loading...' : 'Refresh'}
          </button>
        </div>
      </div>

      <div ref={chartContainerRef} className="chart-container" />
      
      {loading && (
        <div className="chart-loading">
          Loading chart data...
        </div>
      )}
    </div>
  );
};

export default Charts;