import argparse
import asyncio
import pandas as pd
import numpy as np
from ai_engine.models.reinforcement_learning import RLAgent
from app.services.data_service import DataService
from app.db.database import get_db
from app.db.repos.data_repo import DataRepo
from app.utils.logging import ai_logger

async def train_rl_agent(symbol: str, timeframe: str, episodes: int = 100):
    """Main training function for RL agent"""
    print(f"Training RL agent for {symbol} ({timeframe})...")
    
    # Initialize services
    db = next(get_db())
    data_repo = DataRepo(db)
    
    try:
        # Fetch historical data
        data = await data_repo.get_historical_data(symbol, timeframe, limit=5000)
        
        if data.empty:
            print(f"No data available for {symbol}")
            return
        
        # Calculate features
        from data_pipeline.processors.data_processor import DataProcessor
        processor = DataProcessor()
        data = processor.calculate_features(data)
        
        # Initialize RL agent
        rl_agent = RLAgent(state_size=10, action_size=3)
        
        # Training progress
        rewards_history = []
        
        for episode in range(episodes):
            total_reward = 0
            position = 0  # Start flat
            
            # Run through data (simplified)
            for i in range(20, len(data)-1):
                # Prepare state
                state = rl_agent.prepare_state(data, i)
                if state is None:
                    continue
                
                # Choose action
                action = rl_agent.act(state)
                
                # Calculate reward
                current_state_dict = {
                    'close': data['close'].iloc[i],
                    'high': data['high'].iloc[i],
                    'low': data['low'].iloc[i],
                    'volume': data['volume'].iloc[i],
                    'position': position
                }
                
                next_state_dict = {
                    'close': data['close'].iloc[i+1],
                    'high': data['high'].iloc[i+1],
                    'low': data['low'].iloc[i+1],
                    'volume': data['volume'].iloc[i+1]
                }
                
                reward = rl_agent.calculate_reward(current_state_dict, next_state_dict, action)
                total_reward += reward
                
                # Update position
                if action == 1:  # BUY
                    position = 1
                elif action == 2:  # SELL
                    position = -1
                
                # Get next state
                next_state = rl_agent.prepare_state(data, i+1)
                if next_state is not None:
                    done = (i == len(data) - 2)
                    rl_agent.remember(state, action, reward, next_state, done)
            
            # Train agent
            if len(rl_agent.memory) > 32:
                for _ in range(10):
                    rl_agent.replay()
            
            rewards_history.append(total_reward)
            
            if episode % 10 == 0:
                avg_reward = np.mean(rewards_history[-10:])
                print(f"Episode {episode}, Average Reward: {avg_reward:.2f}, Epsilon: {rl_agent.epsilon:.3f}")
        
        # Save trained agent
        model_dir = "ai_engine/models/saved_models"
        os.makedirs(model_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_path = f"{model_dir}/rl_agent_{symbol}_{timeframe}_{timestamp}.h5"
        
        rl_agent.save_model(model_path)
        
        print(f"RL agent trained and saved to: {model_path}")
        print(f"Final average reward: {np.mean(rewards_history[-10:]):.2f}")
        
    except Exception as e:
        print(f"Error training RL agent: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train RL agent for trading')
    parser.add_argument('--symbol', type=str, required=True, help='Trading symbol')
    parser.add_argument('--timeframe', type=str, default='1D', help='Timeframe')
    parser.add_argument('--episodes', type=int, default=100, help='Number of training episodes')
    
    args = parser.parse_args()
    
    asyncio.run(train_rl_agent(args.symbol, args.timeframe, args.episodes))