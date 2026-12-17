"""Telegram utility bot: unit conversions, reminders and word counts."""

import asyncio
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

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
    "/convert <value> <from> <to> - e.g. /convert 10 km mi\n"
    "/remind <seconds> <message> - e.g. /remind 60 stretch\n"
    "/count <text> - count the words in a text"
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


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! I am a utility bot.\n" + HELP)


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


def main():
    token = os.environ["BOT_TOKEN"]
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CommandHandler("convert", convert_command))
    app.add_handler(CommandHandler("count", count_command))
    app.add_handler(CommandHandler("remind", remind_command))
    app.run_polling()


if __name__ == "__main__":
    main()
