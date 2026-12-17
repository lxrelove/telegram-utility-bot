import string
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot import (  # noqa: E402
    HELP,
    convert,
    count_words,
    format_weather,
    generate_password,
    make_qr_code,
    parse_reminder,
    parse_rss,
    slugify,
)


def test_convert():
    assert convert(1, "km", "mi") == pytest.approx(0.621371)
    assert convert(100, "c", "f") == 212


def test_count_words():
    assert count_words("hello brave new world") == 4
    assert count_words("") == 0


def test_parse_reminder():
    assert parse_reminder("60 stretch") == (60, "stretch")
    with pytest.raises(ValueError):
        parse_reminder("soon stretch")


def test_generate_password():
    password = generate_password(20)
    assert len(password) == 20
    assert any(c.islower() for c in password)
    assert any(c.isupper() for c in password)
    assert any(c.isdigit() for c in password)
    assert any(c in string.punctuation for c in password)
    assert generate_password() != generate_password()
    with pytest.raises(ValueError):
        generate_password(4)


def test_slugify():
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("Città del Sole!") == "citta-del-sole"
    assert slugify("  Multiple   spaces  ") == "multiple-spaces"
    assert slugify("!!!") == "untitled"


def test_make_qr_code():
    image = make_qr_code("https://example.com")
    assert image.getvalue()[1:4] == b"PNG"
    with pytest.raises(ValueError):
        make_qr_code("  ")


def test_format_weather():
    data = {"current": {"temperature_2m": 21.5, "relative_humidity_2m": 40, "wind_speed_10m": 12.3}}
    message = format_weather("Rome, Italy", data)
    assert "Rome, Italy" in message
    assert "21.5°C" in message


def test_parse_rss():
    xml = """<rss><channel>
    <item><title>First</title><link>https://example.com/1</link></item>
    <item><title>Second</title><link>https://example.com/2</link></item>
    </channel></rss>"""
    assert parse_rss(xml) == [
        ("First", "https://example.com/1"),
        ("Second", "https://example.com/2"),
    ]
    assert parse_rss(xml, limit=1) == [("First", "https://example.com/1")]


def test_help_lists_commands():
    for command in ("/help", "/password", "/qr", "/slug", "/weather", "/news"):
        assert command in HELP
