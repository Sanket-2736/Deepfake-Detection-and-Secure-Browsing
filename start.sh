#!/bin/bash

# DeepSecure Quick Start Script

echo "🚀 Starting DeepSecure Platform..."
echo ""

# Check if Docker is available
if command -v docker &> /dev/null; then
    echo "✅ Docker detected"
    echo "Building and starting containers..."
    docker-compose up --build
else
    echo "⚠️  Docker not found. Starting in local mode..."
    echo ""
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "Installing dependencies..."
    pip install -r requirements.txt
    
    echo "Starting Flask application..."
    python run.py
fi

