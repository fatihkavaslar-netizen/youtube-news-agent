"""Telegram üzerinden rapor + ses gönderimi."""
from __future__ import annotations

import logging
import os

from telegram import Bot
from telegram.error import TelegramError
from telegram.request import HTTPXRequest


class TelegramNotifier:
    def __init__(self, token: str, chat_id: str) -> None:
        self.token = token
        self.chat_id = chat_id

    @staticmethod
    def _sanitize_markdown(text: str) -> str:
        """Telegram Markdown parse hatalarını önlemek için metni temizler.

        Kapanmamış * ve _ karakterlerini düşürür.
        """
        lines = text.split("\n")
        clean_lines: list[str] = []
        for line in lines:
            if line.count("*") % 2 != 0:
                idx = line.rfind("*")
                line = line[:idx] + line[idx + 1:]
            if line.count("_") % 2 != 0:
                idx = line.rfind("_")
                line = line[:idx] + line[idx + 1:]
            clean_lines.append(line)
        return "\n".join(clean_lines)

    @staticmethod
    def _split_for_telegram(text: str, limit: int = 4000) -> list[str]:
        """Telegram limitine göre satır/kelime sınırında metni böler."""
        parts: list[str] = []
        while text:
            if len(text) <= limit:
                parts.append(text)
                break
            cut = text.rfind("\n", 0, limit)
            if cut < 1000:
                cut = text.rfind(" ", 0, limit)
            if cut < 1000:
                cut = limit
            parts.append(text[:cut])
            text = text[cut:].lstrip()
        return parts

    async def send_report(
        self, markdown_text: str, audio_path: str | None = None
    ) -> None:
        """Markdown raporu (gerekirse parçalı) ve opsiyonel sesi Telegram'a gönderir."""
        request = HTTPXRequest(read_timeout=60, write_timeout=60, connect_timeout=30)
        bot = Bot(token=self.token, request=request)

        try:
            clean_text = self._sanitize_markdown(markdown_text)
            parts = self._split_for_telegram(clean_text)

            for part in parts:
                try:
                    await bot.send_message(
                        chat_id=self.chat_id, text=part, parse_mode="Markdown"
                    )
                except TelegramError:
                    logging.warning(
                        "Markdown parse hatası, plain text olarak gönderiliyor..."
                    )
                    await bot.send_message(chat_id=self.chat_id, text=part)

            logging.info("Rapor Telegram'a başarıyla gönderildi.")

            if audio_path and os.path.exists(audio_path):
                with open(audio_path, "rb") as audio_file:
                    await bot.send_audio(
                        chat_id=self.chat_id,
                        audio=audio_file,
                        title="Günlük Haber Özeti",
                        performer="AI Ajan",
                    )
                logging.info("Podcast Telegram'a başarıyla gönderildi.")

        except TelegramError as e:
            logging.error("Telegram gönderim hatası: %s", e)
        except OSError as e:
            logging.error("Telegram dosya hatası: %s", e)
