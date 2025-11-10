#!/bin/bash

# AI Trading System Deployment Script

set -e

echo "Starting deployment of AI Trading System..."

# Load environment variables
if [ -f .env ]; then
    source .env
else
    echo ".env file not found. Please create one from .env.example"
    exit 1
fi

# Build and start Docker containers
echo "Building and starting Docker containers..."
docker-compose down
docker-compose build
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 30

# Run database migrations
echo "Running database migrations..."
docker-compose exec backend python -c "
from app.db.database import init_db
init_db()
print('Database migrations completed.')
"

# Check service health
echo "Checking service health..."
services=("backend" "frontend" "data_pipeline" "ai_engine")
for service in "${services[@]}"; do
    container_id=$(docker-compose ps -q $service)
    if [ -z "$container_id" ]; then
        echo "Service $service is not running!"
        exit 1
    fi
    echo "Service $service is running."
done

echo "Deployment completed successfully!"
echo "Backend API: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "Grafana: http://localhost:3001"