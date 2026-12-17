"""Telegram utility bot.

Commands for unit conversions, reminders, word counts, secure passwords,
QR codes, slugify, weather (Open-Meteo, no API key) and RSS news.
"""

import asyncio
import io
import json
import os
import re
import secrets
import string
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import segno
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

DEFAULT_NEWS_URL = "https://feeds.bbci.co.uk/news/rss.xml"
USER_AGENT = "telegram-utility-bot/1.0"

CONVERSIONS = {
    ("km", "mi"): lambda v: v * 0.621371,
    ("mi", "km"): lambda v: v / 0.621371,
    ("kg", "lb"): lambda v: v * 2.20462,
    ("lb", "kg"): lambda v: v / 2.20462,
    ("c", "f"): lambda v: v * 9 / 5 + 32,
    ("f", "c"): lambda v: (v - 32) * 5 / 9,
    ("m", "ft"): lambda v: v * 3.28084,
    ("ft", "m"): lambda v: v / 3.28084,
}

HELP = (
    "Commands:\n"
    "/help - show this help\n"
    "/convert <value> <from> <to> - e.g. /convert 10 km mi\n"
    "/remind <seconds> <message> - e.g. /remind 60 stretch\n"
    "/count <text> - count the words in a text\n"
    "/password [length] - generate a secure password (default 16)\n"
    "/qr <text or url> - create a QR code image\n"
    "/slug <text> - turn text into a URL slug\n"
    "/weather <city> - current weather via Open-Meteo\n"
    "/news [rss-url] - latest headlines from an RSS feed"
)


def convert(value, from_unit, to_unit):
    """Convert value between supported units (km/mi, kg/lb, c/f, m/ft)."""
    key = (from_unit.lower(), to_unit.lower())
    if key not in CONVERSIONS:
        raise ValueError(f"Unsupported conversion: {from_unit} -> {to_unit}")
    return CONVERSIONS[key](float(value))


def count_words(text):
    """Return the number of words in text."""
    return len(text.split())


def parse_reminder(text):
    """Parse '<seconds> <message>' into a (seconds, message) tuple."""
    parts = text.split(maxsplit=1)
    if len(parts) != 2:
        raise ValueError("Usage: /remind <seconds> <message>")
    seconds = int(parts[0])
    if seconds <= 0:
        raise ValueError("Seconds must be positive")
    return seconds, parts[1]


def generate_password(length=16):
    """Generate a secure password using the secrets module."""
    length = int(length)
    if not 8 <= length <= 128:
        raise ValueError("Password length must be between 8 and 128")
    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%^&*()-_=+"]
    alphabet = "".join(groups)
    chars = [secrets.choice(group) for group in groups]
    chars += [secrets.choice(alphabet) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def slugify(text):
    """Turn text into a lowercase, hyphenated URL slug."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return slug or "untitled"


def make_qr_code(text):
    """Return a BytesIO containing a PNG QR code for text."""
    if not text.strip():
        raise ValueError("Usage: /qr <text or url>")
    buffer = io.BytesIO()
    segno.make(text, error="m").save(buffer, kind="png", scale=8)
    buffer.seek(0)
    return buffer


def _fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.read()


def format_weather(place, data):
    """Format an Open-Meteo forecast response as a short message."""
    current = data["current"]
    return (
        f"Weather in {place}: {current['temperature_2m']}°C, "
        f"humidity {current['relative_humidity_2m']}%, "
        f"wind {current['wind_speed_10m']} km/h"
    )


def fetch_weather(city):
    """Fetch current weather for a city from Open-Meteo (no API key)."""
    query = urllib.parse.urlencode(
        {"name": city, "count": 1, "language": "en", "format": "json"}
    )
    places = json.loads(_fetch(f"https://geocoding-api.open-meteo.com/v1/search?{query}"))
    results = places.get("results") or []
    if not results:
        raise ValueError(f"Place not found: {city}")
    place = results[0]
    query = urllib.parse.urlencode(
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        }
    )
    data = json.loads(_fetch(f"https://api.open-meteo.com/v1/forecast?{query}"))
    label = place["name"]
    if place.get("country"):
        label += f", {place['country']}"
    return format_weather(label, data)


def parse_rss(xml_text, limit=5):
    """Parse RSS XML into a list of (title, link) tuples."""
    root = ET.fromstring(xml_text)
    items = []
    for item in root.findall(".//item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if title:
            items.append((title, link))
    return items


def fetch_news(url=DEFAULT_NEWS_URL, limit=5):
    """Fetch and parse the latest headlines from an RSS feed."""
    return parse_rss(_fetch(url).decode("utf-8", "replace"), limit=limit)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! I am a utility bot.\n" + HELP)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP)


async def convert_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        value, from_unit, to_unit = context.args
        result = convert(value, from_unit, to_unit)
    except (ValueError, TypeError):
        await update.message.reply_text("Usage: /convert <value> <from> <to>")
        return
    await update.message.reply_text(f"{value} {from_unit} = {result:.4g} {to_unit}")


async def count_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    await update.message.reply_text(f"Words: {count_words(text)}")


async def _send_reminder(bot, chat_id, seconds, message):
    await asyncio.sleep(seconds)
    await bot.send_message(chat_id=chat_id, text=f"Reminder: {message}")


async def remind_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        seconds, message = parse_reminder(" ".join(context.args))
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return
    asyncio.create_task(
        _send_reminder(context.bot, update.effective_chat.id, seconds, message)
    )
    await update.message.reply_text(f"Reminder set in {seconds} seconds.")


async def password_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        length = int(context.args[0]) if context.args else 16
        password = generate_password(length)
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return
    await update.message.reply_text(password)


async def qr_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        image = make_qr_code(" ".join(context.args))
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return
    await update.message.reply_photo(photo=image)


async def slug_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(slugify(" ".join(context.args)))


async def weather_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = " ".join(context.args)
    if not city:
        await update.message.reply_text("Usage: /weather <city>")
        return
    try:
        message = await asyncio.to_thread(fetch_weather, city)
    except Exception as exc:
        message = f"Could not fetch weather: {exc}"
    await update.message.reply_text(message)


async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0] if context.args else DEFAULT_NEWS_URL
    if not url.startswith(("http://", "https://")):
        await update.message.reply_text("Usage: /news [rss-url]")
        return
    try:
        items = await asyncio.to_thread(fetch_news, url)
    except Exception as exc:
        await update.message.reply_text(f"Could not fetch news: {exc}")
        return
    if not items:
        await update.message.reply_text("No headlines found.")
        return
    lines = [f"- {title}\n{link}" if link else f"- {title}" for title, link in items]
    await update.message.reply_text("\n".join(lines), disable_web_page_preview=True)


def main():
    token = os.environ["BOT_TOKEN"]
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("convert", convert_command))
    app.add_handler(CommandHandler("count", count_command))
    app.add_handler(CommandHandler("remind", remind_command))
    app.add_handler(CommandHandler("password", password_command))
    app.add_handler(CommandHandler("qr", qr_command))
    app.add_handler(CommandHandler("slug", slug_command))
    app.add_handler(CommandHandler("weather", weather_command))
    app.add_handler(CommandHandler("news", news_command))
    app.run_polling()


if __name__ == "__main__":
    main()
