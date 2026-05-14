"""youtubeNewsAgent test konfigurasyonu — paylasilan fixture'lar."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest


@pytest.fixture
def mock_gemini_client(monkeypatch):
    """`google.genai.Client` icin mock — gercek API cagrisi yapilmaz."""
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = '{"summary": "test", "importance_score": 5}'
    mock_client.models.generate_content.return_value = mock_response
    monkeypatch.setattr(
        "src.ai_agent.genai.Client", lambda **kwargs: mock_client
    )
    return mock_client


@pytest.fixture
def mock_telegram_bot(monkeypatch):
    """`telegram.Bot` icin mock — gercek HTTP cagrisi yapilmaz."""
    mock_bot = MagicMock()

    async def _send_message(*args, **kwargs):
        return MagicMock()

    async def _send_audio(*args, **kwargs):
        return MagicMock()

    mock_bot.send_message = _send_message
    mock_bot.send_audio = _send_audio
    monkeypatch.setattr("src.notifier.Bot", lambda **kwargs: mock_bot)
    return mock_bot


@pytest.fixture
def sample_video():
    """Ornek video meta verisi."""
    return {
        "id": "test123",
        "title": "Ornek Video",
        "channel": "Test Kanali",
        "url": "https://www.youtube.com/watch?v=test123",
        "duration": 600,
    }


@pytest.fixture
def sample_analysis():
    """Ornek LLM analiz ciktisi."""
    return {
        "summary": "Bu video onemli konulara deginir.",
        "key_claims": ["Iddia 1", "Iddia 2", "Iddia 3"],
        "topics": ["Etiket A"],
        "importance_score": 7,
        "sentiment": "Notr",
    }
