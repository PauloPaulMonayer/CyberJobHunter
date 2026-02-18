#!/usr/bin/env python3
"""
Quick test to verify Telegram bot connection works.
Run this first before running the main job hunter.
"""

import json
import sys
from telegram_notifier import send_telegram_message

# Load config
with open("config.json", "r") as f:
    config = json.load(f)

bot_token = config["telegram_bot_token"]
chat_id = config["telegram_chat_id"]

# Send test message
print("🧪 Testing Telegram bot connection...")
test_message = (
    "✅ <b>CyberJobHunter Test</b>\n\n"
    "הבוט עובד מצוין! 🎉\n"
    "אתה מוכן לקבל עדכוני משרות סייבר.\n\n"
    "💡 הסוכן יחפש משרות באזור המרכז ויעדכן אותך כל בוקר בשעה 8:00."
)

success = send_telegram_message(bot_token, chat_id, test_message)

if success:
    print("✅ Success! Check your Telegram bot for the test message.")
    sys.exit(0)
else:
    print("❌ Failed to send message. Check your bot token and chat ID.")
    sys.exit(1)
