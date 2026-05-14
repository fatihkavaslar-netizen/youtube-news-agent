"""AudioService testleri (edge_tts mock)."""
from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

from src.audio_service import AudioService


def test_generate_podcast_returns_path(monkeypatch, tmp_path):
    out_file = str(tmp_path / "podcast.mp3")

    class FakeCommunicate:
        def __init__(self, text, voice):
            self.text = text
            self.voice = voice

        async def save(self, path):
            with open(path, "wb") as f:
                f.write(b"fake mp3 bytes")

    monkeypatch.setattr("src.audio_service.edge_tts.Communicate", FakeCommunicate)

    service = AudioService()
    result = asyncio.run(service.generate_podcast("test text", output_file=out_file))
    assert result == out_file


def test_generate_podcast_returns_none_on_oserror(monkeypatch, tmp_path):
    class FakeCommunicate:
        def __init__(self, text, voice):
            pass

        async def save(self, path):
            raise OSError("disk full")

    monkeypatch.setattr("src.audio_service.edge_tts.Communicate", FakeCommunicate)

    service = AudioService()
    result = asyncio.run(
        service.generate_podcast("test", output_file=str(tmp_path / "x.mp3"))
    )
    assert result is None
