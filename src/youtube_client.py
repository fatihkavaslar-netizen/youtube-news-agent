"""YouTube video listesi + transkript indirme istemcisi."""
from __future__ import annotations

import glob
import json
import logging
import os
import re
import tempfile
from datetime import datetime, timedelta, timezone

import yt_dlp

_SUB_EXTENSIONS = (".vtt", ".json3", ".srv1", ".srv2", ".srv3", ".ttml", ".srt")
_TIMESTAMP_RE = re.compile(
    r"\d{2}:\d{2}:\d{2}\.\d{3}\s-->\s\d{2}:\d{2}:\d{2}\.\d{3}"
)


class YouTubeClient:
    def __init__(self, max_videos: int = 5) -> None:
        self.max_videos = max_videos
        self.temp_dir = tempfile.gettempdir()
        self.ydl_opts_list: dict = {
            "quiet": True,
            "extract_flat": True,
            "force_generic_extractor": False,
            "ignoreerrors": True,
            "socket_timeout": 30,
        }

    def get_latest_videos(
        self,
        channel_url: str,
        lookback_hours: int = 24,
        channel_name: str | None = None,
    ) -> list[dict]:
        """Kanaldan son `lookback_hours` saat içinde yüklenmiş videoları döndürür.

        ``channel_name`` config.yaml'daki kullanici-tanimli ad (orn. "Onlar TV"):
        ``extract_flat=True`` modunda yt-dlp entry'leri ``uploader`` ve ``channel``
        alanlarini sicakca doldurmaz; bu deger en guvenilir kaynaktir.
        """
        videos: list[dict] = []

        logging.info("Kanal taranıyor: %s", channel_url)
        cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
        cutoff_str = cutoff.strftime("%Y%m%d")

        opts = {
            **self.ydl_opts_list,
            "daterange": yt_dlp.utils.DateRange(cutoff_str, "99991231"),
        }

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                result = ydl.extract_info(channel_url, download=False)

                if result and "entries" in result:
                    # Kanal seviyesi fallback: entry'lerde uploader yoksa
                    # result'taki kanal meta'sini kullan.
                    result_channel = (
                        result.get("channel")
                        or result.get("uploader")
                        or result.get("title")
                    )

                    count = 0
                    for entry in result["entries"]:
                        if not entry:
                            continue
                        if count >= self.max_videos:
                            break

                        video_id = entry.get("id")
                        title = entry.get("title")
                        if not video_id or not title:
                            continue

                        # Tercih sirasi:
                        # 1. Caller'in verdigi config.yaml channel.name
                        # 2. Entry'deki uploader / channel (extract_flat'te
                        #    nadiren dolar)
                        # 3. extract_info sonucunun kanal seviyesi alani
                        # 4. Son care: "Bilinmeyen Kanal"
                        channel = (
                            channel_name
                            or entry.get("uploader")
                            or entry.get("channel")
                            or result_channel
                            or "Bilinmeyen Kanal"
                        )

                        logging.info("Video bulundu: %s (%s)", title, video_id)
                        videos.append({
                            "id": video_id,
                            "title": title,
                            "channel": channel,
                            "url": f"https://www.youtube.com/watch?v={video_id}",
                            "duration": entry.get("duration", 0),
                        })
                        count += 1

        except yt_dlp.utils.DownloadError as e:
            logging.error("Kanal indirme hatası (%s): %s", channel_url, e)
        except (KeyError, TypeError) as e:
            logging.error("Kanal veri parse hatası (%s): %s", channel_url, e)

        return videos

    def get_transcript(self, video_id: str) -> str | None:
        """Altyazıyı indirir; 3 yöntem dener (yt-dlp VTT/JSON3, transcript_api)."""
        logging.info("Transkript indiriliyor: %s", video_id)
        output_template = os.path.join(self.temp_dir, f"temp_subs_{video_id}")

        ydl_opts_subs = {
            "skip_download": True,
            "writesubtitles": True,
            "writeautomaticsub": True,
            "subtitleslangs": ["tr", "en"],
            "subtitlesformat": "vtt/json3/best",
            "outtmpl": output_template,
            "quiet": True,
            "no_warnings": True,
            "ignoreerrors": True,
            "socket_timeout": 30,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts_subs) as ydl:
                ydl.download([f"https://www.youtube.com/watch?v={video_id}"])

            downloaded_files = [
                f
                for f in glob.glob(f"{output_template}*.*")
                if any(f.endswith(ext) for ext in _SUB_EXTENSIONS)
            ]

            if downloaded_files:
                subtitle_file = downloaded_files[0]
                logging.info(
                    "Altyazı dosyası bulundu: %s", os.path.basename(subtitle_file)
                )

                with open(subtitle_file, "r", encoding="utf-8") as f:
                    content = f.read()

                self._cleanup_temp_files(output_template)

                if subtitle_file.endswith(".json3"):
                    clean_text = self._clean_json3(content)
                else:
                    clean_text = self._clean_vtt(content)

                if clean_text and len(clean_text) >= 50:
                    logging.info(
                        "Transkript başarılı (yt-dlp): %d karakter", len(clean_text)
                    )
                    return clean_text
                logging.warning(
                    "Altyazı çok kısa (%d karakter)",
                    len(clean_text) if clean_text else 0,
                )
            else:
                logging.warning("yt-dlp altyazı dosyası oluşturamadı: %s", video_id)

        except yt_dlp.utils.DownloadError as e:
            logging.error("yt-dlp transkript hatası: %s", e)
            self._cleanup_temp_files(output_template)
        except OSError as e:
            logging.error("yt-dlp altyazı dosya hatası: %s", e)
            self._cleanup_temp_files(output_template)

        logging.info("Yedek yöntem deneniyor (youtube_transcript_api): %s", video_id)
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            from youtube_transcript_api._errors import (
                NoTranscriptFound,
                TranscriptsDisabled,
            )
        except ImportError:
            logging.warning(
                "youtube_transcript_api kurulu değil, yedek yöntem atlandı."
            )
            return None

        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            transcript = None
            try:
                transcript = transcript_list.find_transcript(["tr"])
            except NoTranscriptFound:
                pass

            if transcript is None:
                try:
                    transcript = transcript_list.find_generated_transcript(
                        ["tr", "en"]
                    )
                except NoTranscriptFound:
                    pass

            if transcript is not None:
                fetched = transcript.fetch()
                text_parts = [
                    entry.get("text", "") if isinstance(entry, dict) else str(entry)
                    for entry in fetched
                ]
                result = " ".join(text_parts).strip()
                if len(result) >= 50:
                    logging.info(
                        "Transkript başarılı (transcript_api): %d karakter",
                        len(result),
                    )
                    return result

        except (NoTranscriptFound, TranscriptsDisabled) as e:
            logging.warning("youtube_transcript_api: %s", e)
        except Exception as e:  # API kütüphanesi tüm hata sınıflarını export etmiyor
            logging.error(
                "youtube_transcript_api beklenmeyen hata: %s: %s",
                type(e).__name__,
                e,
            )

        logging.warning("Tüm yöntemler başarısız: %s", video_id)
        return None

    def _cleanup_temp_files(self, prefix: str) -> None:
        """Geçici altyazı dosyalarını temizler."""
        for f in glob.glob(f"{prefix}*"):
            try:
                os.remove(f)
            except OSError:
                continue

    def _clean_json3(self, json_content: str) -> str:
        """JSON3 formatındaki altyazıdan metin çıkartır."""
        try:
            data = json.loads(json_content)
        except json.JSONDecodeError as e:
            logging.error("JSON3 parse hatası: %s", e)
            return ""

        texts: list[str] = []
        seen: set[str] = set()
        for event in data.get("events", []):
            for seg in event.get("segs", []):
                text = seg.get("utf8", "").strip()
                if text and text != "\n" and text not in seen:
                    texts.append(text)
                    seen.add(text)
        return " ".join(texts)

    def _clean_vtt(self, vtt_content: str) -> str:
        """VTT formatındaki zaman damgalarını ve gereksiz etiketleri temizler."""
        clean_lines: list[str] = []
        seen_lines: set[str] = set()

        for line in vtt_content.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith(("WEBVTT", "Kind:", "Language:")):
                continue
            if _TIMESTAMP_RE.match(line) or "-->" in line:
                continue

            line = re.sub(r"<[^>]+>", "", line)

            if line not in seen_lines:
                clean_lines.append(line)
                seen_lines.add(line)

        return " ".join(clean_lines)
