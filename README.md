# Telegram Utility Bot

A small Python Telegram bot with everyday utilities. No API keys are needed besides your Telegram bot token: weather data comes from [Open-Meteo](https://open-meteo.com/) and news from public RSS feeds.

## Commands

- `/help` — list all commands
- `/convert <value> <from> <to>` — unit conversions (km/mi, kg/lb, °C/°F, m/ft), e.g. `/convert 10 km mi`
- `/remind <seconds> <message>` — a simple reminder, e.g. `/remind 60 stretch`
- `/count <text>` — word count
- `/password [length]` — generate a secure password (default 16 characters, 8–128)
- `/qr <text or url>` — create a QR code image
- `/slug <text>` — turn text into a URL slug, e.g. `Città del Sole!` → `citta-del-sole`
- `/weather <city>` — current weather via Open-Meteo (no API key)
- `/news [rss-url]` — latest headlines from an RSS feed (defaults to BBC News)

## Run

```bash
pip install -r requirements.txt
BOT_TOKEN=<your-token> python bot.py
```

## Test

```bash
pytest
```
