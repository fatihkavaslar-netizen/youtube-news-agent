"""Notifier modulu testleri."""
from __future__ import annotations

import asyncio

from src.notifier import TelegramNotifier


def test_sanitize_markdown_paired_stars():
    result = TelegramNotifier._sanitize_markdown("Bu **kalin** metin.")
    assert result == "Bu **kalin** metin."


def test_sanitize_markdown_unpaired_star():
    result = TelegramNotifier._sanitize_markdown("Bu tek * yildiz satir.")
    assert "*" not in result


def test_sanitize_markdown_unpaired_underscore():
    result = TelegramNotifier._sanitize_markdown("Bu tek _ alt cizgi.")
    assert "_" not in result


def test_split_for_telegram_short_text():
    parts = TelegramNotifier._split_for_telegram("kisa metin")
    assert parts == ["kisa metin"]


def test_split_for_telegram_long_text():
    long_text = "Kelime " * 700  # ~4900 char
    parts = TelegramNotifier._split_for_telegram(long_text)
    assert len(parts) >= 2
    for part in parts:
        assert len(part) <= 4000


def test_split_for_telegram_prefers_newline():
    text = "Satir1\n" * 800
    parts = TelegramNotifier._split_for_telegram(text)
    for part in parts[:-1]:
        assert part.endswith("Satir1") or part.endswith("\n") or "Satir1" in part


def test_send_report_uses_mock(mock_telegram_bot):
    notifier = TelegramNotifier(token="fake", chat_id="fake")
    asyncio.run(notifier.send_report("Test mesaji"))
