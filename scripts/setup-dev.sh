#!/bin/bash
# Local Development Setup Script for Unix/WSL

set -e

echo "================================================="
echo "Instagram AI SaaS - Local Development Setup"
echo "================================================="

# Navigate to project directory
cd "$(dirname "$0")/.."

# Check Python version
echo "Checking Python version..."
python3 --version || python --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "Please edit .env with your credentials"
fi

# Create logs directory
mkdir -p logs

echo "================================================="
echo "Setup complete!"
echo "================================================="
echo ""
echo "Next steps:"
echo "1. Start PostgreSQL on port 5432"
echo "2. Start Redis on port 6379"
echo "3. Run: source venv/bin/activate"
echo "4. Run: uvicorn backend.main:app --reload"
echo "5. Run: rq worker default automation ai"
echo ""
echo "API Docs: http://localhost:8000/docs"