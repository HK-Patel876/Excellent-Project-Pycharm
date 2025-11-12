"""Reinforcement learning agent with guarded TensorFlow dependency."""
import numpy as np
import pandas as pd
from collections import deque
import random
from typing import Dict, List, Tuple
import json
import os

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import Dense, LSTM, Dropout
    from tensorflow.keras.optimizers import Adam
    HAS_TF = True
except Exception:
    tf = None
    Sequential = None
    load_model = None
    Dense = LSTM = Dropout = None
    Adam = None
    HAS_TF = False


class RLAgent:
    def __init__(self, state_size: int = 10, action_size: int = 3, 
                 memory_size: int = 2000, gamma: float = 0.95,
                 epsilon: float = 1.0, epsilon_min: float = 0.01,
                 epsilon_decay: float = 0.995, learning_rate: float = 0.001):
        
        self.state_size = state_size
        self.action_size = action_size
        self.memory = deque(maxlen=memory_size)
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.learning_rate = learning_rate
        self.model = None
        self.target_model = None
        if HAS_TF:
            self.model = self._build_model()
            self.target_model = self._build_model()
        self.update_target_frequency = 100
        self.step_count = 0
        
        # Action mapping
        self.actions = {0: 'HOLD', 1: 'BUY', 2: 'SELL'}
    
    def _build_model(self):
        """Build DQN model"""
        model = Sequential([
            Dense(64, input_dim=self.state_size, activation='relu'),
            Dropout(0.3),
            Dense(32, activation='relu'),
            Dropout(0.3),
            Dense(16, activation='relu'),
            Dense(self.action_size, activation='linear')
        ])
        
        model.compile(loss='mse', optimizer=Adam(learning_rate=self.learning_rate))
        return model
    
    def remember(self, state: np.ndarray, action: int, reward: float, 
                 next_state: np.ndarray, done: bool):
        """Store experience in replay memory"""
        self.memory.append((state, action, reward, next_state, done))
    
    def act(self, state: np.ndarray) -> int:
        """Choose action using epsilon-greedy policy"""
        if np.random.random() <= self.epsilon:
            return random.randrange(self.action_size)
        
        q_values = self.model.predict(state.reshape(1, -1), verbose=0)
        return np.argmax(q_values[0])
    
    def replay(self, batch_size: int = 32):
        """Train model on random batch from memory"""
        if len(self.memory) < batch_size:
            return
        
        minibatch = random.sample(self.memory, batch_size)
        
        for state, action, reward, next_state, done in minibatch:
            target = reward
            if not done:
                target = reward + self.gamma * np.amax(
                    self.target_model.predict(next_state.reshape(1, -1), verbose=0)[0]
                )
            
            target_f = self.model.predict(state.reshape(1, -1), verbose=0)
            target_f[0][action] = target
            
            self.model.fit(state.reshape(1, -1), target_f, epochs=1, verbose=0)
        
        # Update epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        
        # Update target network periodically
        self.step_count += 1
        if self.step_count % self.update_target_frequency == 0:
            self.update_target_model()
    
    def update_target_model(self):
        """Update target model with current model weights"""
        self.target_model.set_weights(self.model.get_weights())
    
    def calculate_reward(self, current_state: Dict, next_state: Dict, action: int) -> float:
        """Calculate reward for action"""
        # Get price changes
        current_price = current_state['close']
        next_price = next_state['close']
        price_change = (next_price - current_price) / current_price
        
        # Get position from state
        position = current_state.get('position', 0)  # -1: short, 0: flat, 1: long
        
        reward = 0
        
        if action == 1:  # BUY
            if position == 0:  # Enter long
                reward = price_change * 100  # Reward proportional to price change
            elif position == -1:  # Cover short
                reward = -price_change * 100  # Inverse for short covering
            else:  # Already long
                reward = -0.1  # Small penalty for redundant action
        
        elif action == 2:  # SELL
            if position == 0:  # Enter short
                reward = -price_change * 100  # Inverse for short
            elif position == 1:  # Close long
                reward = price_change * 100  # Reward for closing at profit
            else:  # Already short
                reward = -0.1  # Small penalty for redundant action
        
        else:  # HOLD
            if position == 1:  # Holding long
                reward = price_change * 50  # Smaller reward for holding
            elif position == -1:  # Holding short
                reward = -price_change * 50  # Smaller reward for holding short
            else:  # Flat
                reward = 0  # No reward/punishment for holding flat
        
        # Add risk-adjusted component
        volatility = current_state.get('volatility', 0.01)
        risk_adjustment = -abs(reward) * volatility * 10
        reward += risk_adjustment
        
        return reward
    
    def prepare_state(self, data: pd.DataFrame, current_index: int, 
                     lookback: int = 10) -> np.ndarray:
        """Prepare state vector from market data"""
        if current_index < lookback:
            return None
        
        state_data = data.iloc[current_index-lookback:current_index]
        
        # Normalize features
        features = []
        
        # Price features
        current_price = state_data['close'].iloc[-1]
        features.extend([
            (state_data['close'].iloc[-1] - state_data['close'].iloc[0]) / state_data['close'].iloc[0],
            state_data['high'].max() / current_price - 1,
            1 - state_data['low'].min() / current_price,
            state_data['volume'].mean() / state_data['volume'].iloc[-1] if state_data['volume'].iloc[-1] > 0 else 0
        ])
        
        # Technical indicators
        if 'rsi' in state_data.columns:
            features.append(state_data['rsi'].iloc[-1] / 100)  # Normalize RSI
        if 'macd' in state_data.columns:
            features.append(state_data['macd'].iloc[-1])
        if 'bb_position' in state_data.columns:
            features.append(state_data['bb_position'].iloc[-1])
        
        # Ensure state size matches expected
        while len(features) < self.state_size:
            features.append(0)
        
        return np.array(features[:self.state_size])
    
    async def update_policy(self, symbol: str, data: pd.DataFrame):
        """Update RL policy with new data"""
        try:
            # Simulate trading episodes
            for episode in range(10):  # Run 10 episodes
                total_reward = 0
                position = 0  # Start flat
                
                for i in range(20, len(data)-1):  # Skip first 20 for indicators
                    current_state_dict = {
                        'close': data['close'].iloc[i],
                        'high': data['high'].iloc[i],
                        'low': data['low'].iloc[i],
                        'volume': data['volume'].iloc[i],
                        'position': position,
                        'volatility': data.get('volatility', 0.01).iloc[i] if 'volatility' in data.columns else 0.01
                    }
                    
                    next_state_dict = {
                        'close': data['close'].iloc[i+1],
                        'high': data['high'].iloc[i+1],
                        'low': data['low'].iloc[i+1],
                        'volume': data['volume'].iloc[i+1]
                    }
                    
                    state = self.prepare_state(data, i)
                    if state is None:
                        continue
                    
                    action = self.act(state)
                    reward = self.calculate_reward(current_state_dict, next_state_dict, action)
                    total_reward += reward
                    
                    # Update position based on action
                    if action == 1:  # BUY
                        position = 1
                    elif action == 2:  # SELL
                        position = -1
                    # HOLD doesn't change position
                    
                    next_state = self.prepare_state(data, i+1)
                    if next_state is not None:
                        done = (i == len(data) - 2)
                        self.remember(state, action, reward, next_state, done)
                
                # Train on accumulated experiences
                if len(self.memory) > 32:
                    for _ in range(10):  # Multiple training steps
                        self.replay()
            
            # Save updated model
            model_path = f"ai_engine/models/saved_models/rl_agent_{symbol}.h5"
            self.save_model(model_path)
            
            return True
            
        except Exception as e:
            print(f"Error updating RL policy for {symbol}: {e}")
            return False
    
    def save_model(self, filepath: str):
        """Save RL model"""
        self.model.save(filepath)
        
        metadata = {
            'state_size': self.state_size,
            'action_size': self.action_size,
            'epsilon': self.epsilon,
            'gamma': self.gamma
        }
        
        metadata_path = filepath.replace('.h5', '_metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
    
    def load_model(self, filepath: str):
        """Load RL model"""
        self.model = load_model(filepath)
        
        metadata_path = filepath.replace('.h5', '_metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
                self.epsilon = metadata['epsilon']
                self.gamma = metadata['gamma']