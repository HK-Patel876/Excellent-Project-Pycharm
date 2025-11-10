#!/bin/bash

# AI Trading System Environment Setup Script

echo "Setting up AI Trading System environment..."

# Check if Python 3.9+ is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 could not be found. Please install Python 3.9 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "Python version: $PYTHON_VERSION"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv trading_env
source trading_env/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p logs
mkdir -p data
mkdir -p ai_engine/models/saved_models

# Set up environment variables
echo "Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Please update the .env file with your API keys and configuration."
else
    echo ".env file already exists."
fi

# Set up database
echo "Setting up database..."
python -c "
from app.db.database import init_db
init_db()
print('Database tables created successfully.')
"

echo "Environment setup completed successfully!"
echo "To activate the virtual environment, run: source trading_env/bin/activate"
echo "Please update the .env file with your API keys before running the system."