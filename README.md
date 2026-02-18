# 🔍 CyberJobHunter

**Automated cybersecurity job search agent** — searches LinkedIn & Indeed for security roles in Israel and delivers daily Telegram notifications.

Built by [Paulo Monayer](https://github.com/PauloPaulMonayer) | [LinkedIn](https://www.linkedin.com/in/paulo-monayer/) | [Portfolio](https://paulomonayer.com)

---

## ✨ Features

- 🤖 **Automated daily search** — runs on a schedule with no manual work
- 📱 **Telegram notifications** — sends all new jobs directly to your phone
- 🌍 **Multi-source scraping** — searches LinkedIn and Indeed simultaneously
- 🔍 **Smart filtering** — filters by location (Central Israel) and cybersecurity relevance
- 🚫 **Deduplication** — never sends the same job twice
- 📦 **Batch delivery** — sends jobs in groups of 10 to avoid rate limits
- ☁️ **Cloud-ready** — designed to run 24/7 on Google Cloud free tier

---

## 🎯 Target Roles

```
SOC Analyst | Security Analyst | Cyber Security | Threat Analyst
Incident Response | Security Operations | SIEM Analyst | Cloud Security
```

---

## 📁 Project Structure

```
cyber_job_hunter/
├── main.py                  # Entry point — orchestrates the full job search flow
├── job_scraper.py           # Scrapes LinkedIn & Indeed for cybersecurity jobs
├── telegram_notifier.py     # Sends formatted job alerts via Telegram Bot API
├── test_telegram.py         # Quick test: verifies Telegram bot connection works
├── config.template.json     # ⚠️ Copy this → config.json and fill in your credentials
├── run.sh                   # Linux/Mac: run the bot manually
├── install_on_cloud.sh      # Google Cloud VM: one-command install script
└── .gitignore               # Protects your config.json and sensitive files
```

---

## ⚡ Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/PauloPaulMonayer/CyberJobHunter.git
cd CyberJobHunter
```

### 2. Install dependencies
```bash
pip install requests beautifulsoup4
```

### 3. Set up your credentials
```bash
cp config.template.json config.json
```

Edit `config.json` and fill in your values:
```json
{
    "telegram_bot_token": "YOUR_BOT_TOKEN_HERE",
    "telegram_chat_id": "YOUR_CHAT_ID_HERE"
}
```

> **How to get these:**
> - **Bot Token:** Message [@BotFather](https://t.me/botfather) on Telegram → `/newbot`
> - **Chat ID:** Message [@userinfobot](https://t.me/userinfobot) on Telegram

### 4. Test your bot
```bash
python3 test_telegram.py
```

### 5. Run
```bash
python3 main.py
```

---

## ☁️ Deploy to Google Cloud (Free, 24/7)

Run automatically every day without keeping your computer on:

```bash
# On your Google Cloud VM (e2-micro - Always Free):
bash install_on_cloud.sh

# Schedule daily at 12:00 PM Israel time (10:00 UTC):
(crontab -l 2>/dev/null; echo "0 10 * * * cd ~/cyber_job_hunter && python3 main.py >> logs.txt 2>&1") | crontab -
```

---

## 🛡️ Security

- `config.json` is excluded from git via `.gitignore` — your tokens stay private
- **Never commit `config.json`** with real credentials
- If your token is ever exposed, regenerate it via [@BotFather](https://t.me/botfather)

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.8+ |
| Web Scraping | BeautifulSoup4, Requests |
| Notifications | Telegram Bot API |
| Scheduling | Linux Cron |
| Cloud | Google Cloud Platform (e2-micro free tier) |
| Deduplication | MD5 hash + seen_jobs.json |

---

## 👨‍💻 Author

**Paulo Monayer** — NOC Engineer @ ThetaRay | Aspiring SOC Analyst | IDF 8200 Alumni

- GitHub: [@PauloPaulMonayer](https://github.com/PauloPaulMonayer)
- LinkedIn: [paulo-monayer](https://www.linkedin.com/in/paulo-monayer/)
- Portfolio: [paulomonayer.com](https://paulomonayer.com)

---

⭐ If this helped you, give it a star!

**Version:** 1.0 | **Last Updated:** February 2026
