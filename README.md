# Telegram Utility Bot

A small Python Telegram bot with everyday utilities.

## Features

- `/convert <value> <from> <to>` — unit conversions (km/mi, kg/lb, °C/°F, m/ft)
- `/remind <seconds> <message>` — a simple reminder
- `/count <text>` — word count

## Run

```bash
pip install -r requirements.txt
BOT_TOKEN=<your-token> python bot.py
```

## Test

```bash
pytest
```
