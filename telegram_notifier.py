"""
Telegram Notifier Module
Sends formatted job listings to Telegram bot.
"""

import requests
import json
from typing import List, Dict


def send_telegram_message(bot_token: str, chat_id: str, message: str) -> bool:
    """Send a message via Telegram Bot API."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending Telegram message: {e}")
        return False


def format_job_message(jobs: List[Dict]) -> str:
    """Format job listings into a nice Telegram message."""
    if not jobs:
        return "🔍 <b>עדכון משרות סייבר יומי</b>\n\nלא נמצאו משרות חדשות היום. נמשיך לחפש!"

    header = f"🔍 <b>עדכון משרות סייבר יומי</b>\n"
    header += f"📊 נמצאו <b>{len(jobs)}</b> משרות רלוונטיות\n"
    header += "━" * 30 + "\n\n"

    job_entries = []
    for i, job in enumerate(jobs, 1):
        entry = f"<b>{i}. {job.get('title', 'N/A')}</b>\n"
        if job.get("company"):
            entry += f"🏢 {job['company']}\n"
        if job.get("location"):
            entry += f"📍 {job['location']}\n"
        if job.get("source"):
            entry += f"🌐 מקור: {job['source']}\n"
        if job.get("url"):
            entry += f"🔗 <a href=\"{job['url']}\">לצפייה במשרה</a>\n"
        if job.get("date"):
            entry += f"📅 {job['date']}\n"
        job_entries.append(entry)

    footer = "\n━" * 30 + "\n"
    footer += "💡 <i>בהצלחה בחיפוש! - CyberJobHunter Bot</i>"

    return header + "\n".join(job_entries) + footer


def send_jobs_to_telegram(bot_token: str, chat_id: str, jobs: List[Dict]) -> bool:
    """Format and send job listings to Telegram."""
    message = format_job_message(jobs)

    # Telegram has a 4096 char limit, split if needed
    if len(message) <= 4096:
        return send_telegram_message(bot_token, chat_id, message)

    # Split into multiple messages
    chunks = []
    current_chunk = ""
    for line in message.split("\n"):
        if len(current_chunk) + len(line) + 1 > 4000:
            chunks.append(current_chunk)
            current_chunk = line + "\n"
        else:
            current_chunk += line + "\n"
    if current_chunk:
        chunks.append(current_chunk)

    success = True
    for chunk in chunks:
        if not send_telegram_message(bot_token, chat_id, chunk):
            success = False
    return success
