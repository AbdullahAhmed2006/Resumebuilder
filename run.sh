#!/bin/bash

# Resume Builder - Complete Setup & Run Script (Linux/Mac)
# This script installs all dependencies and starts the app

echo ""
echo "============================================"
echo "   Resume Builder - Complete Setup"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "[Step 1/5] Checking Python version..."
python3 --version
echo ""

# Check/Create virtual environment
if [ ! -d "venv" ]; then
    echo "[Step 2/5] Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "[Step 2/5] Virtual environment already exists."
fi

# Activate virtual environment
echo "[Step 3/5] Activating virtual environment and installing dependencies..."
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt --quiet >/dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install Python dependencies"
    exit 1
fi

# Run health check
echo "[Step 4/5] Running health checks..."
python3 health_check.py
if [ $? -ne 0 ]; then
    echo "WARNING: Some checks failed, but continuing..."
fi

echo ""
echo "============================================"
echo "   Setup Complete! Starting Server..."
echo "============================================"
echo ""
echo "[Step 5/5] Starting Flask Server..."
echo ""
echo "Frontend and Backend Running at:"
echo "   Local:     http://localhost:5000"
echo "   Network:   http://YOUR_IP_ADDRESS:5000"
echo ""
echo "To find your IP address:"
echo "   Run: ifconfig (Linux) or ipconfig (Mac)"
echo ""
echo "Example: http://192.168.1.100:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start Flask app
python app.py
