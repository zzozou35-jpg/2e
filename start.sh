#!/bin/bash

echo "🤖 Starting Gaming Quiz Bot..."
echo "=============================="

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "❌ Please edit .env and add your Discord token:"
    echo "   DISCORD_TOKEN=your_token_here"
    echo ""
    echo "Get your token from: https://discord.com/developers/applications"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt --quiet

# Create data directory
mkdir -p data

# Run the bot
echo ""
echo "🚀 Launching bot..."
echo "=============================="
echo ""
python main.py
