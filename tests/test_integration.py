"""End-to-end mock entegrasyon testi: config → DB → AI → Telegram akisi."""
from __future__ import annotations

import asyncio
import os
from unittest.mock import MagicMock, patch

import pytest
import yaml

VALID_CONFIG = {
    "api_keys": {
        "gemini": "fake_gemini_key",
        "telegram_bot_token": "fake_token",
        "telegram_chat_id": "12345",
    },
    "settings": {
        "model_name": "gemini-2.5-flash",
        "tts_voice": "tr-TR-AhmetNeural",
        "lookback_hours": 24,
        "max_videos_per_channel": 2,
        "log_level": "WARNING",
        "log_file": "agent.log",
        "log_max_bytes": 1024,
        "log_backup_count": 1,
    },
    "prompts": {
        "analyze_video": "{title}|{channel}|{transcript}",
        "synthesize_report": "{data_str}",
    },
    "channels": [
        {"name": "Test Kanal", "url": "https://www.youtube.com/@testkanal/videos"}
    ],
}


def _write_config(tmp_path, overrides=None):
    cfg = dict(VALID_CONFIG)
    if overrides:
        cfg = {**cfg, **overrides}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.dump(cfg, allow_unicode=True), encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# load_config — pozitif/negatif yollar
# ---------------------------------------------------------------------------


def test_load_config_valid(tmp_path, monkeypatch):
    _write_config(tmp_path)
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    import main
    cfg = main.load_config()
    assert cfg["channels"][0]["url"].startswith("https://www.youtube.com/")


def test_load_config_missing_file(tmp_path, monkeypatch):
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    import main
    with pytest.raises(SystemExit):
        main.load_config()


def test_load_config_invalid_yaml(tmp_path, monkeypatch):
    p = tmp_path / "config.yaml"
    p.write_text("api_keys: {gemini:\n   - bad: indent", encoding="utf-8")
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    import main
    with pytest.raises(SystemExit):
        main.load_config()


def test_load_config_placeholder_key(tmp_path, monkeypatch):
    cfg = {**VALID_CONFIG}
    cfg["api_keys"] = {**cfg["api_keys"], "gemini": "BURAYA_GEMINI"}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.dump(cfg, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    import main
    with pytest.raises(SystemExit):
        main.load_config()


def test_load_config_env_var_override(tmp_path, monkeypatch):
    cfg = {**VALID_CONFIG}
    cfg["api_keys"] = {**cfg["api_keys"], "gemini": "BURAYA_GEMINI"}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.dump(cfg, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    monkeypatch.setenv("GEMINI_API_KEY", "env_value")
    import main
    result = main.load_config()
    assert result["api_keys"]["gemini"] == "env_value"


def test_load_config_invalid_channel_url(tmp_path, monkeypatch):
    cfg = {**VALID_CONFIG}
    cfg["channels"] = [{"name": "X", "url": "https://example.com/notyoutube"}]
    p = tmp_path / "config.yaml"
    p.write_text(yaml.dump(cfg, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    import main
    with pytest.raises(SystemExit):
        main.load_config()


def test_load_config_empty_channels(tmp_path, monkeypatch):
    cfg = {**VALID_CONFIG, "channels": []}
    p = tmp_path / "config.yaml"
    p.write_text(yaml.dump(cfg, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    import main
    with pytest.raises(SystemExit):
        main.load_config()


# ---------------------------------------------------------------------------
# E2E: tum modulleri mock'la, main() akisinin DB ye kayit attigini ve
# notifier'a islenmis veriyle gittigini dogrula.
# ---------------------------------------------------------------------------


def test_e2e_full_pipeline(tmp_path, monkeypatch):
    _write_config(tmp_path)
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    monkeypatch.chdir(tmp_path)

    fake_video = {
        "id": "abc999",
        "title": "Test Video",
        "channel": "Test Kanal",
        "url": "https://www.youtube.com/watch?v=abc999",
        "duration": 600,
    }

    fake_analysis = {
        "summary": "Ozet",
        "importance_score": 8,
        "key_claims": ["Iddia"],
    }

    fake_synthesis = {
        "daily_synthesis_markdown": "# Sentez",
        "podcast_script": "Merhaba bugun gundemde...",
    }

    sent_messages: list[str] = []

    async def _mock_send_report(self, markdown_text, audio_path=None):
        sent_messages.append(markdown_text)

    async def _mock_generate_podcast(self, text, output_file=None):
        return None

    with patch("src.youtube_client.YouTubeClient.get_latest_videos",
               return_value=[fake_video]), \
         patch("src.youtube_client.YouTubeClient.get_transcript",
               return_value="Bu yeterince uzun bir transkript metnidir " * 5), \
         patch("src.ai_agent.GeminiAgent.analyze_video",
               return_value=fake_analysis), \
         patch("src.ai_agent.GeminiAgent.synthesize_daily_report",
               return_value=fake_synthesis), \
         patch("src.ai_agent.genai.Client", return_value=MagicMock()), \
         patch("src.audio_service.AudioService.generate_podcast",
               new=_mock_generate_podcast), \
         patch("src.notifier.TelegramNotifier.send_report",
               new=_mock_send_report):
        import main
        asyncio.run(main.main())

    db_path = tmp_path / "agent_memory.db"
    assert db_path.exists()
    assert len(sent_messages) == 1
    assert "Test Video" in sent_messages[0]
    assert "# Sentez" in sent_messages[0]


def test_e2e_skips_already_processed(tmp_path, monkeypatch):
    _write_config(tmp_path)
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    monkeypatch.chdir(tmp_path)

    from src.database import ProcessedVideo, init_db
    db_path = str(tmp_path / "agent_memory.db")
    session = init_db(db_path)
    session.add(ProcessedVideo(id="dup1", title="Var", channel="CH"))
    session.commit()
    session.close()
    session.bind.dispose()

    fake_video = {
        "id": "dup1",
        "title": "Var",
        "channel": "CH",
        "url": "https://www.youtube.com/watch?v=dup1",
        "duration": 100,
    }

    analyze_mock = MagicMock()
    sent_messages: list[str] = []

    async def _mock_send_report(self, markdown_text, audio_path=None):
        sent_messages.append(markdown_text)

    with patch("src.youtube_client.YouTubeClient.get_latest_videos",
               return_value=[fake_video]), \
         patch("src.ai_agent.GeminiAgent.analyze_video", analyze_mock), \
         patch("src.ai_agent.genai.Client", return_value=MagicMock()), \
         patch("src.notifier.TelegramNotifier.send_report",
               new=_mock_send_report):
        import main
        asyncio.run(main.main())

    analyze_mock.assert_not_called()
    assert sent_messages == []


def test_check_environment_runs(tmp_path, monkeypatch, capsys):
    _write_config(tmp_path)
    monkeypatch.setattr("main.SCRIPT_DIR", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    import main
    code = main.check_environment()
    assert code == 0
    out = capsys.readouterr().out
    assert "Tum kontroller basarili" in out
