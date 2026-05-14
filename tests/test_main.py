"""main.py fonksiyon-seviyesi testleri (setup_logging vb.).

Tam main() integration testi `tests/test_integration.py` icinde; burada
sadece guvenlikle ilintili davranislar (HTTP istemcilerinin loglarinin
suturulmesi) dogrulanir.
"""
from __future__ import annotations

import logging

import main


def test_setup_logging_silences_httpx_to_prevent_token_leak(tmp_path, monkeypatch):
    """httpx/httpcore/urllib3 INFO loglari WARNING'e cekilmis olmali.

    python-telegram-bot ve google-genai httpx kullaniyor; httpx INFO
    seviyesinde her istegin URL'sini logluyor. Telegram bot URL'leri
    /bot<TOKEN>/sendMessage seklinde token tasiyor -> log'a sizinti.
    setup_logging bu loglarin INFO seviyesinde cikmasini engellemeli.
    """
    monkeypatch.chdir(tmp_path)
    settings = {
        "log_file": str(tmp_path / "agent.log"),
        "log_level": "INFO",
    }

    main.setup_logging(settings)

    for name in ("httpx", "httpcore", "urllib3"):
        level = logging.getLogger(name).level
        assert level >= logging.WARNING, (
            f"{name} logger seviyesi {level} (WARNING={logging.WARNING}'den "
            f"asagida); HTTP URL'leri INFO olarak loglanir ve token sizar."
        )


def test_setup_logging_creates_file_handler_with_utf8(tmp_path, monkeypatch):
    """Log dosyasi UTF-8 ile yazilmali (Turkce karakterli mesajlar icin)."""
    monkeypatch.chdir(tmp_path)
    log_path = tmp_path / "agent.log"
    settings = {"log_file": str(log_path), "log_level": "INFO"}

    main.setup_logging(settings)
    logging.info("Turkce karakter testi: cigdem ozdemir sener")

    # Handler'i flush ve kapat
    for handler in logging.getLogger().handlers:
        handler.flush()
        if hasattr(handler, "close"):
            try:
                handler.close()
            except Exception:
                pass

    assert log_path.exists()
    content = log_path.read_text(encoding="utf-8")
    assert "Turkce karakter testi" in content
