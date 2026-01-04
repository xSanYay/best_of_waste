#!/bin/bash

# Genesis Bharat Startup Script

echo "🚀 Starting Genesis Bharat..."

# Check if python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 and try again."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "⬇️  Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads
mkdir -p certificates

# Start the server
echo "✅ Starting FastAPI Backend Server..."
echo "🌍 Open http://localhost:8000 in your browser to test the API docs"
echo "📱 Open frontend/index.html in your browser to test the UI"

cd backend
uvicorn main:app --reload --port 8000
