FROM tensorflow/tensorflow:2.13.0-gpu

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create model directory
RUN mkdir -p /app/models/saved_models

# Create shared directory
RUN mkdir -p /shared_data

# Start application
CMD ["python", "main.py"]