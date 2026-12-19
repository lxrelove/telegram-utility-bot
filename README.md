# Telegram Utility Bot

## What it does

A small Python Telegram bot that provides everyday utilities directly in a Telegram chat:

- unit conversions;
- one-off reminders;
- word counting;
- secure password generation;
- QR code images;
- URL slug generation;
- current weather for a place name;
- the latest headlines from a public RSS feed.

No API keys are needed apart from the Telegram bot token. Weather data comes from [Open-Meteo](https://open-meteo.com/), and news comes from public RSS feeds.

## Requirements

- Python 3.10 or newer (the code uses modern type-hint syntax);
- a Telegram account and a bot token created with [@BotFather](https://t.me/BotFather);
- an internet connection, so the bot can reach Telegram, Open-Meteo and the RSS feed;
- the packages listed in `requirements.txt`:
  - `python-telegram-bot[job-queue]>=21,<23`
  - `httpx>=0.27`
  - `qrcode[pil]>=7.4`

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/lxrelove/telegram-utility-bot.git
   cd telegram-utility-bot
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows, activate it with `.venv\Scripts\activate` instead.

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set the bot token as an environment variable. Never commit the token to the repository:

   ```bash
   export BOT_TOKEN="your-telegram-bot-token"
   ```

   On Windows PowerShell, use `$env:BOT_TOKEN = "your-telegram-bot-token"`.

## Running it

1. Start the bot from the repository folder:

   ```bash
   python bot.py
   ```

2. Open Telegram and send `/start` or `/help` to your bot.
3. Try one of the commands below.
4. Stop the bot with `Ctrl+C` in the terminal.

The bot uses long polling, so it does not need a public web server or a webhook URL. It only responds while the process is running.

## Usage examples

| Command | What it does | Example |
| --- | --- | --- |
| `/start` | Shows the welcome message and command list | `/start` |
| `/help` | Lists all commands | `/help` |
| `/convert <value> <from> <to>` | Converts units: `km`/`mi`, `kg`/`lb`, `c`/`f`, `m`/`ft` | `/convert 10 km mi` |
| `/remind <seconds> <message>` | Sends the message back after the delay | `/remind 60 stretch` |
| `/count <text>` | Counts the words in the text | `/count hello brave new world` |
| `/password [length]` | Generates a secure password (default 16 characters, allowed range 8-128) | `/password 24` |
| `/qr <text or url>` | Replies with a QR code PNG image | `/qr https://example.com` |
| `/slug <text>` | Turns text into a URL slug | `/slug Città del Sole!` |
| `/weather <place>` | Shows current temperature, humidity and wind | `/weather Rome` |
| `/news [feed url]` | Shows up to five headlines (BBC News by default) | `/news` |

For example, `/slug Città del Sole!` replies with `citta-del-sole`, and `/convert 100 c f` replies with the equivalent temperature in degrees Fahrenheit.

## Tests

The helper functions are covered by unit tests. Run them with:

```bash
python -m unittest discover -s tests
```

## Project structure

```text
telegram-utility-bot/
|-- bot.py              # All bot logic: commands, helpers and entry point
|-- requirements.txt    # Python dependencies
|-- tests/
|   `-- test_bot.py     # Unit tests for the helper functions
|-- .gitignore
`-- README.md
```

## Limits

- Reminders are kept in memory only: restarting the bot cancels any pending reminder, and there is no way to list or cancel a reminder once set.
- `/convert` supports only the four unit pairs listed above, in either direction.
- `/password` accepts lengths from 8 to 128 characters only.
- `/weather` uses the first geocoding result for the place name, so ambiguous names may resolve to a different place than expected. It shows current conditions only, with no forecast.
- `/news` reads RSS feeds only (not Atom), shows at most five headlines, and only accepts `http://` or `https://` feed URLs.
- External services can be slow or unavailable; weather and news requests time out after 10 seconds and the bot replies with an error message.
- The bot has no database, user accounts or settings: every command is stateless apart from pending reminders.
- Keep the bot token secret. Anyone who has it can control the bot.
