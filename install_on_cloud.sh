#!/bin/bash
# CyberJobHunter - Cloud Installation Script
# This script installs everything needed on Ubuntu server

set -e

echo "========================================="
echo "CyberJobHunter - Cloud Setup"
echo "========================================="
echo ""

# Update system
echo "[1/6] Updating system..."
sudo apt update && sudo apt upgrade -y

# Install Python
echo "[2/6] Installing Python..."
sudo apt install python3 python3-pip -y

# Install packages
echo "[3/6] Installing Python packages..."
pip3 install requests beautifulsoup4 --break-system-packages

# Create project directory
echo "[4/6] Creating project directory..."
mkdir -p ~/cyber_job_hunter
cd ~/cyber_job_hunter

# Create config.json
echo "[5/6] Creating config.json..."
cat > config.json << 'EOF'
{
    "telegram_bot_token": "YOUR_BOT_TOKEN_HERE",
    "telegram_chat_id": "YOUR_CHAT_ID_HERE",
    "search_keywords": [
        "SOC Analyst",
        "Security Analyst",
        "Cyber Security",
        "Threat Analyst",
        "Incident Response",
        "Security Operations",
        "SIEM Analyst",
        "Cloud Security Analyst"
    ],
    "location": "Central Israel",
    "max_results_per_message": 15,
    "search_last_hours": 24
}
EOF

echo ""
echo "⚠️  IMPORTANT: Edit config.json and replace YOUR_BOT_TOKEN_HERE and YOUR_CHAT_ID_HERE with your real values!"
echo ""

echo "[6/6] Now you need to upload the Python files:"
echo "  - telegram_notifier.py"
echo "  - job_scraper.py"
echo "  - main.py"
echo "  - test_telegram.py"
echo ""
echo "Use SCP or copy-paste them manually."
echo ""
echo "========================================="
echo "Setup complete! Next steps:"
echo "1. Upload Python files"
echo "2. Test: python3 test_telegram.py"
echo "3. Setup cron: crontab -e"
echo "========================================="
