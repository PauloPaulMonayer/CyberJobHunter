#!/bin/bash
# CyberJobHunter - Quick run script

cd "$(dirname "$0")"

echo "=========================================="
echo "🔍 CyberJobHunter Starting..."
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install it first."
    exit 1
fi

# Check if dependencies are installed
python3 -c "import requests, bs4" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing dependencies..."
    pip3 install requests beautifulsoup4 --user
fi

# Run the job hunter
python3 main.py

echo ""
echo "=========================================="
echo "✅ Done! Check your Telegram bot."
echo "=========================================="
