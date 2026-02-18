#!/usr/bin/env python3
"""
CyberJobHunter - Daily Cybersecurity Job Search Agent
Searches LinkedIn, Indeed, AllJobs & Google for SOC/Security roles
and sends results to Telegram.

Author: Paulo Monayer's AI Assistant
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from job_scraper import search_all_jobs
from telegram_notifier import send_jobs_to_telegram, send_telegram_message


def load_config(config_path: str = None) -> dict:
    """Load configuration from config.json."""
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), "config.json")

    with open(config_path, "r") as f:
        config = json.load(f)

    # Validate required fields
    if config["telegram_bot_token"] == "YOUR_BOT_TOKEN_HERE":
        print("❌ Error: Please set your Telegram Bot Token in config.json!")
        print("   1. Talk to @BotFather on Telegram")
        print("   2. Create a new bot with /newbot")
        print("   3. Copy the token to config.json")
        sys.exit(1)

    if config["telegram_chat_id"] == "YOUR_CHAT_ID_HERE":
        print("❌ Error: Please set your Telegram Chat ID in config.json!")
        print(f"   1. Send any message to your bot")
        print(f"   2. Visit: https://api.telegram.org/bot{config['telegram_bot_token']}/getUpdates")
        print(f"   3. Copy the chat.id value to config.json")
        sys.exit(1)

    return config


def main():
    """Main execution."""
    print(f"\n{'='*50}")
    print(f"🔍 CyberJobHunter - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}\n")

    # Load config
    config = load_config()
    bot_token = config["telegram_bot_token"]
    chat_id = config["telegram_chat_id"]

    # Search for jobs
    seen_jobs_path = os.path.join(os.path.dirname(__file__), "seen_jobs.json")
    jobs = search_all_jobs(seen_jobs_path=seen_jobs_path)

    # Send to Telegram
    if jobs:
        print(f"\n📤 Sending {len(jobs)} jobs to Telegram...")
        success = send_jobs_to_telegram(bot_token, chat_id, jobs)
        if success:
            print("✅ Jobs sent to Telegram successfully!")
        else:
            print("⚠️ Some messages may have failed to send.")
    else:
        # Send "no new jobs" message
        msg = (
            f"🔍 <b>עדכון משרות סייבר יומי</b>\n"
            f"📅 {datetime.now().strftime('%d/%m/%Y')}\n\n"
            f"לא נמצאו משרות חדשות היום.\n"
            f"נמשיך לחפש מחר! 💪"
        )
        send_telegram_message(bot_token, chat_id, msg)
        print("📭 No new jobs found. Notification sent.")

    print(f"\n{'='*50}")
    print("✅ Done!")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    main()
