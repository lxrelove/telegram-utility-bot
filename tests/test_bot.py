import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot import convert, count_words, parse_reminder  # noqa: E402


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
