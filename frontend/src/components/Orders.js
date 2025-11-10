import React, { useState, useEffect, useContext } from 'react';
import { SystemContext } from '../contexts/SystemContext';
import { fetchOrders, placeOrder } from '../services/api';

const Orders = () => {
  const { orders, setOrders } = useContext(SystemContext);
  const [loading, setLoading] = useState(true);
  const [orderForm, setOrderForm] = useState({
    symbol: '',
    side: 'buy',
    quantity: '',
    type: 'market'
  });

  useEffect(() => {
    loadOrders();
    const interval = setInterval(loadOrders, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadOrders = async () => {
    try {
      const data = await fetchOrders();
      setOrders(data);
    } catch (error) {
      console.error('Error loading orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await placeOrder(orderForm);
      setOrderForm({ symbol: '', side: 'buy', quantity: '', type: 'market' });
      loadOrders(); // Reload orders
    } catch (error) {
      alert(`Error placing order: ${error.response?.data?.detail || error.message}`);
    }
  };

  const handleChange = (e) => {
    setOrderForm({
      ...orderForm,
      [e.target.name]: e.target.value
    });
  };

  if (loading) {
    return <div>Loading orders...</div>;
  }

  return (
    <div className="orders">
      <h1>Orders</h1>
      
      <form onSubmit={handleSubmit} className="order-form">
        <input
          type="text"
          name="symbol"
          value={orderForm.symbol}
          onChange={handleChange}
          placeholder="Symbol"
          required
        />
        <select name="side" value={orderForm.side} onChange={handleChange}>
          <option value="buy">Buy</option>
          <option value="sell">Sell</option>
        </select>
        <input
          type="number"
          name="quantity"
          value={orderForm.quantity}
          onChange={handleChange}
          placeholder="Quantity"
          required
        />
        <select name="type" value={orderForm.type} onChange={handleChange}>
          <option value="market">Market</option>
          <option value="limit">Limit</option>
        </select>
        <button type="submit">Place Order</button>
      </form>

      <div className="orders-list">
        <h2>Order History</h2>
        {orders.length === 0 ? (
          <p>No orders found</p>
        ) : (
          <table className="orders-table">
            <thead>
              <tr>
                <th>Symbol</th>
                <th>Side</th>
                <th>Quantity</th>
                <th>Type</th>
                <th>Status</th>
                <th>Filled Qty</th>
                <th>Filled Price</th>
              </tr>
            </thead>
            <tbody>
              {orders.map(order => (
                <tr key={order.id}>
                  <td>{order.symbol}</td>
                  <td className={`side ${order.side}`}>{order.side}</td>
                  <td>{order.quantity}</td>
                  <td>{order.type}</td>
                  <td className={`status ${order.status}`}>{order.status}</td>
                  <td>{order.filled_quantity}</td>
                  <td>${order.filled_price?.toFixed(2) || 'N/A'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default Orders;