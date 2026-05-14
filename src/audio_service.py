"""edge-tts ile metni MP3'e çeviren servis."""
from __future__ import annotations

import logging

import edge_tts


class AudioService:
    def __init__(self, voice: str = "tr-TR-AhmetNeural") -> None:
        self.voice = voice

    async def generate_podcast(
        self, text: str, output_file: str = "output/daily_podcast.mp3"
    ) -> str | None:
        """Metni MP3 dosyasına çevirir; başarısızsa None döner."""
        try:
            logging.info("Podcast sesi oluşturuluyor...")
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(output_file)
            logging.info("Podcast kaydedildi: %s", output_file)
            return output_file
        except OSError as e:
            logging.error("TTS dosya hatası: %s", e)
            return None
        except Exception as e:  # edge_tts kendi hata sınıflarını export etmiyor
            logging.error("TTS Hatası: %s: %s", type(e).__name__, e)
            return None
