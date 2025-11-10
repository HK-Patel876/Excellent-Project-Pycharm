import pandas as pd
import argparse
from ai_engine.models.lstm_model import LSTMModel
from app.services.data_service import DataService

async def main():
    parser = argparse.ArgumentParser(description='Train LSTM model')
    parser.add_argument('--symbol', type=str, required=True, help='Stock symbol')
    parser.add_argument('--timeframe', type=str, default='1D', help='Timeframe')
    parser.add_argument('--epochs', type=int, default=100, help='Number of epochs')
    
    args = parser.parse_args()
    
    # Fetch historical data
    data_service = DataService()
    data = await data_service.get_historical_data(args.symbol, args.timeframe, 5000)
    
    if data.empty:
        print("No data available for training")
        return
    
    # Train LSTM model
    lstm_model = LSTMModel()
    history = lstm_model.train(data, epochs=args.epochs)
    
    # Save model
    model_path = f"models/lstm_{args.symbol}_{args.timeframe}.h5"
    lstm_model.save_model(model_path)
    
    print(f"Model trained and saved to {model_path}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())