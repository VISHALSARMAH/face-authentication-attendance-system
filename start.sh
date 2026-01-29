#!/bin/bash

echo "🚀 Starting Face Authentication Attendance System Web UI..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating data directories..."
mkdir -p data/users
mkdir -p data/embeddings
mkdir -p data/attendance

# Start the Flask app
echo ""
echo "✅ Setup complete!"
echo "🌐 Starting web server..."
echo "📱 Open your browser to: http://localhost:5001"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
