from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from datetime import datetime
import random
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import alpaca_trade_api as tradeapi

app = FastAPI(title="AI Trading System - Quick Start")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files from the frontend build directory
app.mount("/", StaticFiles(directory="../frontend/build", html=True), name="static")

# Set up Alpaca API
ALPACA_API_KEY = "your_api_key"
ALPACA_SECRET_KEY = "your_secret_key"
ALPACA_BASE_URL = "https://paper-api.alpaca.markets"  # Use paper trading for testing

api = tradeapi.REST(ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL)

@app.get("/")
async def root():
    return {
        "message": "🚀 AI Trading System is Running!",
        "status": "active",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/status")
async def system_status():
    return {
        "status": "trading",
        "total_pnl": 1523.75,
        "daily_pnl": 125.50,
        "ai_confidence": 0.82,
        "active_positions": 3,
        "total_trades": 47,
        "win_rate": 0.68,
        "last_update": datetime.utcnow().isoformat()
    }

@app.get("/api/positions")
async def get_positions():
    return {
        "positions": [
            {
                "symbol": "AAPL",
                "quantity": 100,
                "entry_price": 148.50,
                "current_price": 155.25,
                "unrealized_pnl": 675.00,
                "side": "long",
                "change_percent": 4.55
            },
            {
                "symbol": "TSLA",
                "quantity": 25,
                "entry_price": 210.75,
                "current_price": 225.30,
                "unrealized_pnl": 363.75,
                "side": "long",
                "change_percent": 6.90
            },
            {
                "symbol": "BTC/USDT",
                "quantity": 0.5,
                "entry_price": 42500.00,
                "current_price": 43250.75,
                "unrealized_pnl": 375.38,
                "side": "long",
                "change_percent": 1.76
            }
        ]
    }

@app.get("/api/orders")
async def get_orders():
    return {
        "orders": [
            {
                "id": "ORD_001",
                "symbol": "MSFT",
                "side": "BUY",
                "quantity": 50,
                "price": 335.20,
                "status": "filled",
                "timestamp": datetime.utcnow().isoformat()
            },
            {
                "id": "ORD_002",
                "symbol": "GOOGL",
                "side": "SELL",
                "quantity": 30,
                "price": 142.75,
                "status": "pending",
                "timestamp": datetime.utcnow().isoformat()
            }
        ]
    }

@app.get("/api/ai/decision/{symbol}")
async def get_ai_decision(symbol: str):
    # Mock AI decision logic
    actions = ["BUY", "SELL", "HOLD"]
    action_weights = [0.4, 0.3, 0.3]  # 40% buy, 30% sell, 30% hold

    action = random.choices(actions, weights=action_weights)[0]
    confidence = round(random.uniform(0.65, 0.95), 2)

    reasons = {
        "BUY": "Strong bullish indicators and positive momentum",
        "SELL": "Overbought conditions and resistance level reached",
        "HOLD": "Market uncertainty, waiting for clearer signals"
    }

    return {
        "symbol": symbol,
        "action": action,
        "confidence": confidence,
        "reason": reasons[action],
        "timestamp": datetime.utcnow().isoformat(),
        "price_target": round(random.uniform(100, 500), 2),
        "timeframe": "1-3 days"
    }

@app.get("/api/market/data/{symbol}")
async def get_market_data(symbol: str):
    # Generate mock market data
    base_price = random.uniform(50, 500)
    return {
        "symbol": symbol,
        "price": round(base_price, 2),
        "change": round(random.uniform(-10, 10), 2),
        "change_percent": round(random.uniform(-3, 3), 2),
        "volume": random.randint(1000000, 50000000),
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/real-data/{symbol}")
async def get_real_data(symbol: str):
    try:
        # Get the last 100 bars of the symbol
        bars = api.get_bars(symbol, tradeapi.TimeFrame.Day, limit=100).df
        # Convert to list of dictionaries
        data = []
        for index, row in bars.iterrows():
            data.append({
                "timestamp": index.isoformat(),
                "open": row['open'],
                "high": row['high'],
                "low": row['low'],
                "close": row['close'],
                "volume": row['volume']
            })
        return {"symbol": symbol, "data": data}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print("🤖 AI TRADING SYSTEM - QUICK START")
    print("=" * 50)
    print("📍 Local URL: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("📊 Health Check: http://localhost:8000/health")
    print("💹 System Status: http://localhost:8000/api/status")
    print("🔄 Positions: http://localhost:8000/api/positions")
    print("🔮 AI Decisions: http://localhost:8000/api/ai/decision/AAPL")
    print("=" * 50)
    print("Starting server...")

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")