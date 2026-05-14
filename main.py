"""youtubeNewsAgent giriş noktası — config + orchestration."""
from __future__ import annotations

import argparse
import asyncio
import logging
import logging.handlers
import os
import re
import sys
from typing import Any

import yaml

# Windows konsolu varsayilan code page (cp1254/cp437) ile gelir; UTF-8'e
# zorlamak Turkce karakterli loglarin StreamHandler'da bozulmasini engeller
# (cron loglari ve Task Scheduler ciktisi UTF-8 saklanir).
if sys.platform == "win32":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(SCRIPT_DIR)

from src import __version__
from src.database import ProcessedVideo, init_db
from src.youtube_client import YouTubeClient
from src.ai_agent import GeminiAgent
from src.audio_service import AudioService
from src.reporter import Reporter
from src.notifier import TelegramNotifier

_YT_CHANNEL_URL_RE = re.compile(
    r"^https?://(www\.)?youtube\.com/(@[\w\-\.]+|channel/[\w\-]+|c/[\w\-]+|user/[\w\-]+)(/videos)?/?$",
    re.IGNORECASE,
)


def load_config() -> dict[str, Any]:
    """config.yaml + ortam değişkenlerinden konfigürasyonu yükler."""
    config_path = os.path.join(SCRIPT_DIR, "config.yaml")
    if not os.path.isfile(config_path):
        print(f"HATA: {config_path} bulunamadı. Önce install.bat çalıştırın.")
        sys.exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f) or {}
    except yaml.YAMLError as e:
        print(f"HATA: config.yaml okunamadı: {e}")
        sys.exit(1)
    except OSError as e:
        print(f"HATA: config.yaml açılamadı: {e}")
        sys.exit(1)

    cfg.setdefault("api_keys", {})
    cfg.setdefault("settings", {})
    cfg.setdefault("prompts", {})
    cfg.setdefault("channels", [])

    required_keys = [
        ("api_keys", "gemini", "GEMINI_API_KEY"),
        ("api_keys", "telegram_bot_token", "TELEGRAM_BOT_TOKEN"),
        ("api_keys", "telegram_chat_id", "TELEGRAM_CHAT_ID"),
    ]
    for section, key, env_var in required_keys:
        env_val = os.environ.get(env_var, "")
        if env_val:
            cfg[section][key] = env_val
            continue
        val = cfg[section].get(key, "")
        if not val or "BURAYA" in str(val):
            print(
                f"HATA: config.yaml → {section}.{key} ayarlanmamış "
                f"(veya {env_var} ortam değişkeni tanımlı değil)."
            )
            sys.exit(1)

    if not cfg["channels"]:
        print("HATA: config.yaml → channels listesi boş.")
        sys.exit(1)

    invalid_channels = [
        c for c in cfg["channels"]
        if not isinstance(c, dict)
        or not c.get("url")
        or not _YT_CHANNEL_URL_RE.match(str(c["url"]))
    ]
    if invalid_channels:
        for c in invalid_channels:
            name = (c or {}).get("name", "?")
            url = (c or {}).get("url", "?")
            print(
                f"HATA: channels[].url gecersiz: name={name!r} url={url!r} "
                "(beklenen: https://www.youtube.com/@kanal[/videos])."
            )
        sys.exit(1)

    if not cfg["prompts"].get("analyze_video") or not cfg["prompts"].get(
        "synthesize_report"
    ):
        print("HATA: config.yaml → prompts.analyze_video / synthesize_report eksik.")
        sys.exit(1)

    return cfg


def log_config_summary(cfg: dict[str, Any]) -> None:
    """Calistirma basinda config ozetini logla (sirsiz)."""
    s = cfg["settings"]
    logging.info(
        "Calistirma yapilanmasi: v%s | model=%s | lookback=%dh | "
        "max_videos=%d | kanal_sayisi=%d | tts=%s",
        __version__,
        s.get("model_name", "?"),
        s.get("lookback_hours", 0),
        s.get("max_videos_per_channel", 0),
        len(cfg["channels"]),
        s.get("tts_voice", "?"),
    )


def setup_logging(settings: dict[str, Any]) -> None:
    """RotatingFileHandler + StreamHandler ile loglamayı kurar."""
    log_level = getattr(
        logging, settings.get("log_level", "INFO").upper(), logging.INFO
    )
    root_logger = logging.getLogger()
    root_logger.handlers.clear()

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.handlers.RotatingFileHandler(
                settings.get("log_file", "agent.log"),
                maxBytes=settings.get("log_max_bytes", 5 * 1024 * 1024),
                backupCount=settings.get("log_backup_count", 3),
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
    )

    # CRITICAL: httpx (python-telegram-bot ve google-genai bagimliligi)
    # her HTTP isteginin URL'sini INFO seviyesinde logluyor. Telegram bot
    # API URL formati: /bot<TOKEN>/sendMessage  -> bot tokeni log'a yazilir.
    # WARNING'e cekerek bu sizintiyi durduruyoruz; gercek hatalar (4xx/5xx)
    # zaten exception olarak yukari catiliyor.
    for noisy in ("httpx", "httpcore", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


async def main() -> int:
    """Ana iş akışı: kanal tara → analiz et → sentezle → rapor & podcast & gönder.

    Returns:
        0  Sentez & gönderim başarılı (ya da gerçekten yeni video yok).
        1  Yeni videolar bulundu ama AI analizi tamamen başarısız (sessiz
           başarısızlığı engellemek için kasten 1 döner).
        2  Sentez veya rapor üretimi başarısız.
    """
    config = load_config()
    settings = config["settings"]
    api_keys = config["api_keys"]

    setup_logging(settings)
    log_config_summary(config)

    podcast_path = settings.get("podcast_path", "output/daily_podcast.mp3")
    os.makedirs(os.path.dirname(podcast_path) or ".", exist_ok=True)

    db_session = init_db(settings.get("db_path", "agent_memory.db"))

    try:
        yt_client = YouTubeClient(
            max_videos=settings.get("max_videos_per_channel", 5)
        )
        ai_agent = GeminiAgent(
            api_key=api_keys["gemini"],
            model_name=settings.get("model_name", "gemini-2.5-flash"),
            prompts=config["prompts"],
        )
        audio_service = AudioService(
            voice=settings.get("tts_voice", "tr-TR-AhmetNeural")
        )
        notifier = TelegramNotifier(
            token=api_keys["telegram_bot_token"],
            chat_id=api_keys["telegram_chat_id"],
        )

        logging.info("Ajan başlatıldı. Kanallar taranıyor...")
        analyzed_videos_buffer: list[dict[str, Any]] = []
        lookback = settings.get("lookback_hours", 24)

        videos_discovered = 0
        videos_already_processed = 0
        videos_no_transcript = 0
        videos_analysis_failed = 0

        for channel in config["channels"]:
            videos = yt_client.get_latest_videos(
                channel["url"],
                lookback_hours=lookback,
                channel_name=channel.get("name"),
            )

            for video in videos:
                videos_discovered += 1
                exists = (
                    db_session.query(ProcessedVideo)
                    .filter_by(id=video["id"])
                    .first()
                )
                if exists:
                    videos_already_processed += 1
                    logging.info("Video zaten işlenmiş: %s", video["title"])
                    continue

                logging.info("Yeni video işleniyor: %s", video["title"])
                transcript = yt_client.get_transcript(video["id"])

                if not transcript:
                    videos_no_transcript += 1
                    logging.warning("Transkript yok, atlanıyor: %s", video["title"])
                    db_session.add(
                        ProcessedVideo(
                            id=video["id"],
                            title=video["title"],
                            channel=video["channel"],
                        )
                    )
                    db_session.commit()
                    continue

                analysis = ai_agent.analyze_video(
                    video["title"], video["channel"], transcript
                )

                if analysis:
                    analyzed_videos_buffer.append({
                        "id": video["id"],
                        "title": video["title"],
                        "channel": video["channel"],
                        "url": video["url"],
                        "analysis": analysis,
                        "score": analysis.get("importance_score", 0),
                    })
                    db_session.add(
                        ProcessedVideo(
                            id=video["id"],
                            title=video["title"],
                            channel=video["channel"],
                        )
                    )
                    db_session.commit()
                else:
                    # Analiz null dondu: AI hatalari _generate_with_retry
                    # icinde detayli loglanir; burada sayariz, DB'ye yazmayiz
                    # (sonraki run'da tekrar denenebilsin).
                    videos_analysis_failed += 1

        new_eligible = (
            videos_discovered - videos_already_processed - videos_no_transcript
        )

        if not analyzed_videos_buffer:
            if new_eligible > 0:
                logging.error(
                    "Tum AI analizleri basarisiz: discovered=%d already=%d "
                    "no_transcript=%d eligible=%d analyzed=0 failed=%d. "
                    "Cron sessiz basarisizligi engellemek icin exit 1.",
                    videos_discovered, videos_already_processed,
                    videos_no_transcript, new_eligible, videos_analysis_failed,
                )
                return 1
            logging.info(
                "Islenecek yeni video bulunamadi (discovered=%d already=%d "
                "no_transcript=%d).",
                videos_discovered, videos_already_processed, videos_no_transcript,
            )
            return 0

        logging.info(
            "Toplam %d yeni video analiz edildi (discovered=%d, "
            "already=%d, no_transcript=%d, analysis_failed=%d). Sentezleniyor...",
            len(analyzed_videos_buffer), videos_discovered,
            videos_already_processed, videos_no_transcript,
            videos_analysis_failed,
        )

        synthesis_result = ai_agent.synthesize_daily_report(
            [v["analysis"] for v in analyzed_videos_buffer]
        )

        if not synthesis_result:
            logging.error("Sentez başarısız.")
            return 2

        final_markdown = Reporter.create_markdown_report(
            synthesis_result["daily_synthesis_markdown"],
            analyzed_videos_buffer,
        )

        podcast_script = synthesis_result.get("podcast_script", "Özet bulunamadı.")
        podcast_file = await audio_service.generate_podcast(
            podcast_script, output_file=podcast_path
        )

        logging.info("Rapor Telegram'a gönderiliyor...")
        await notifier.send_report(final_markdown, podcast_file)

        logging.info("Görev tamamlandı.")
        return 0
    finally:
        db_session.close()


def check_environment() -> int:
    """Config + bagimlilik + DB yazilabilirlik dogrulamasi (gercek is yapmaz)."""
    print(f"youtubeNewsAgent v{__version__} — ortam kontrolu")
    print("-" * 50)

    config = load_config()
    print("[OK] config.yaml gecerli")
    print(f"     - {len(config['channels'])} kanal")
    print(f"     - model: {config['settings'].get('model_name', '?')}")

    db_path = config["settings"].get("db_path", "agent_memory.db")
    try:
        session = init_db(db_path)
        session.close()
        session.bind.dispose()
        print(f"[OK] veritabani yazilabilir: {db_path}")
    except OSError as e:
        print(f"[HATA] veritabani: {e}")
        return 1

    podcast_path = config["settings"].get("podcast_path", "output/daily_podcast.mp3")
    out_dir = os.path.dirname(podcast_path) or "."
    try:
        os.makedirs(out_dir, exist_ok=True)
        print(f"[OK] output dizini: {out_dir}")
    except OSError as e:
        print(f"[HATA] output dizini: {e}")
        return 1

    for mod_name in ("yt_dlp", "google.genai", "telegram", "edge_tts", "sqlalchemy"):
        try:
            __import__(mod_name)
            print(f"[OK] modul: {mod_name}")
        except ImportError as e:
            print(f"[HATA] modul: {mod_name} -> {e}")
            return 1

    print("-" * 50)
    print("Tum kontroller basarili. `python main.py` ile calistirabilirsiniz.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="youtubeNewsAgent",
        description="Periyodik YouTube haber ajani — analiz + rapor + Telegram.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Config + bagimlilik + DB dogrulamasi yapar, gercek is yapmaz.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"youtubeNewsAgent {__version__}",
    )
    args = parser.parse_args()

    if args.check:
        sys.exit(check_environment())

    sys.exit(asyncio.run(main()))
