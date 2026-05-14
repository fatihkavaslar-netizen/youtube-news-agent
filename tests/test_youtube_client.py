"""YouTubeClient VTT/JSON3 + mock get_latest_videos / get_transcript testleri."""
from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import yt_dlp

from src.youtube_client import YouTubeClient


def _make_client() -> YouTubeClient:
    return YouTubeClient(max_videos=3)


# ---------------------------------------------------------------------------
# get_latest_videos — yt_dlp.YoutubeDL mock
# ---------------------------------------------------------------------------


def _mock_ydl(extract_info_return):
    """Context-manager olarak davranan YoutubeDL mock'u uretir."""
    mock_instance = MagicMock()
    mock_instance.extract_info.return_value = extract_info_return
    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=mock_instance)
    cm.__exit__ = MagicMock(return_value=False)
    return MagicMock(return_value=cm)


def test_get_latest_videos_returns_filtered_list():
    client = _make_client()
    fake_result = {
        "entries": [
            {"id": "v1", "title": "Video 1", "uploader": "CH", "duration": 600},
            {"id": "v2", "title": "Video 2", "uploader": "CH", "duration": 300},
            {"id": "v3", "title": "Video 3", "uploader": "CH", "duration": 900},
            {"id": "v4", "title": "Video 4 (limit ustu)", "uploader": "CH", "duration": 100},
        ]
    }
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(fake_result)):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")

    assert len(videos) == 3  # max_videos=3
    assert videos[0]["id"] == "v1"
    assert videos[0]["url"] == "https://www.youtube.com/watch?v=v1"
    assert videos[2]["id"] == "v3"


def test_get_latest_videos_skips_empty_entries():
    client = _make_client()
    fake_result = {
        "entries": [
            None,
            {"id": "v1", "title": "Var", "uploader": "CH"},
            {"id": "", "title": "Bos id"},
            {"id": "v2", "title": ""},
        ]
    }
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(fake_result)):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")

    assert len(videos) == 1
    assert videos[0]["id"] == "v1"


def test_get_latest_videos_handles_none_result():
    client = _make_client()
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(None)):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")
    assert videos == []


def test_get_latest_videos_handles_download_error():
    client = _make_client()
    cm = MagicMock()
    cm.__enter__ = MagicMock(side_effect=yt_dlp.utils.DownloadError("network down"))
    cm.__exit__ = MagicMock(return_value=False)

    with patch(
        "src.youtube_client.yt_dlp.YoutubeDL", MagicMock(return_value=cm)
    ):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")

    assert videos == []


def test_get_latest_videos_default_uploader():
    """Hicbir kanal kaynagi yoksa son care 'Bilinmeyen Kanal'."""
    client = _make_client()
    fake_result = {"entries": [{"id": "v1", "title": "Test"}]}
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(fake_result)):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")

    assert videos[0]["channel"] == "Bilinmeyen Kanal"


def test_get_latest_videos_uses_caller_channel_name():
    """Caller'in verdigi `channel_name` her seye gore one cikar (config.yaml)."""
    client = _make_client()
    fake_result = {
        "channel": "yt-dlp tarafindan bulunan ad",
        "entries": [
            {"id": "v1", "title": "Test", "uploader": "entry uploader"},
        ],
    }
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(fake_result)):
        videos = client.get_latest_videos(
            "https://youtube.com/@x/videos",
            channel_name="Onlar TV",
        )

    assert videos[0]["channel"] == "Onlar TV"


def test_get_latest_videos_falls_back_to_result_level_channel():
    """Entry'de uploader yok, ama extract_info root'unda kanal adi mevcut."""
    client = _make_client()
    fake_result = {
        "channel": "Resmi Kanal Adi",
        "entries": [{"id": "v1", "title": "Test"}],
    }
    with patch("src.youtube_client.yt_dlp.YoutubeDL", _mock_ydl(fake_result)):
        videos = client.get_latest_videos("https://youtube.com/@x/videos")

    assert videos[0]["channel"] == "Resmi Kanal Adi"


# ---------------------------------------------------------------------------
# get_transcript — yt_dlp + dosya I/O mock
# ---------------------------------------------------------------------------


def test_get_transcript_uses_vtt_when_available(tmp_path, monkeypatch):
    client = _make_client()
    monkeypatch.setattr(client, "temp_dir", str(tmp_path))

    vtt_path = tmp_path / "temp_subs_abc123.tr.vtt"
    vtt_path.write_text(
        "WEBVTT\n\n00:00:00.000 --> 00:00:05.000\nMerhaba dunya bu bir test "
        "metnidir uzunluk en az elli karakter olmalidir tamam mi.\n",
        encoding="utf-8",
    )

    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=MagicMock(download=MagicMock()))
    cm.__exit__ = MagicMock(return_value=False)

    with patch(
        "src.youtube_client.yt_dlp.YoutubeDL", MagicMock(return_value=cm)
    ):
        result = client.get_transcript("abc123")

    assert result is not None
    assert "Merhaba dunya" in result


def test_get_transcript_uses_json3_when_only_json3_present(tmp_path, monkeypatch):
    client = _make_client()
    monkeypatch.setattr(client, "temp_dir", str(tmp_path))

    json3_path = tmp_path / "temp_subs_def456.json3"
    json3_data = {
        "events": [
            {"segs": [{"utf8": "Bu bir transkript metnidir uzun olmali "}]},
            {"segs": [{"utf8": "ve elli karakteri gecmelidir mutlaka tamam."}]},
        ]
    }
    json3_path.write_text(json.dumps(json3_data), encoding="utf-8")

    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=MagicMock(download=MagicMock()))
    cm.__exit__ = MagicMock(return_value=False)

    with patch(
        "src.youtube_client.yt_dlp.YoutubeDL", MagicMock(return_value=cm)
    ):
        result = client.get_transcript("def456")

    assert result is not None
    assert "transkript" in result


def test_get_transcript_returns_none_when_no_subtitles(tmp_path, monkeypatch):
    client = _make_client()
    monkeypatch.setattr(client, "temp_dir", str(tmp_path))

    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=MagicMock(download=MagicMock()))
    cm.__exit__ = MagicMock(return_value=False)

    with patch(
        "src.youtube_client.yt_dlp.YoutubeDL", MagicMock(return_value=cm)
    ), patch.dict("sys.modules", {"youtube_transcript_api": None}):
        result = client.get_transcript("nosubs")

    assert result is None


def test_get_transcript_too_short_subtitle_returns_none(tmp_path, monkeypatch):
    client = _make_client()
    monkeypatch.setattr(client, "temp_dir", str(tmp_path))

    short_vtt = tmp_path / "temp_subs_short.tr.vtt"
    short_vtt.write_text(
        "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nKisa\n", encoding="utf-8"
    )

    cm = MagicMock()
    cm.__enter__ = MagicMock(return_value=MagicMock(download=MagicMock()))
    cm.__exit__ = MagicMock(return_value=False)

    with patch(
        "src.youtube_client.yt_dlp.YoutubeDL", MagicMock(return_value=cm)
    ), patch.dict("sys.modules", {"youtube_transcript_api": None}):
        result = client.get_transcript("short")

    assert result is None


# ---------------------------------------------------------------------------
# Mevcut VTT / JSON3 cleaner testleri
# ---------------------------------------------------------------------------


def test_clean_vtt_removes_timestamps():
    client = _make_client()
    vtt = """WEBVTT
Kind: captions
Language: tr

00:00:00.000 --> 00:00:05.000
Merhaba dunya

00:00:05.000 --> 00:00:10.000
Bu bir test
"""
    result = client._clean_vtt(vtt)
    assert "Merhaba dunya" in result
    assert "Bu bir test" in result
    assert "-->" not in result
    assert "WEBVTT" not in result


def test_clean_vtt_removes_html_tags():
    client = _make_client()
    vtt = """WEBVTT

00:00:00.000 --> 00:00:05.000
<c.colorE5E5E5>Temiz metin</c>
"""
    result = client._clean_vtt(vtt)
    assert "Temiz metin" in result
    assert "<c." not in result


def test_clean_vtt_deduplicates():
    client = _make_client()
    vtt = """WEBVTT

00:00:00.000 --> 00:00:05.000
Tekrar satir

00:00:05.000 --> 00:00:10.000
Tekrar satir
"""
    result = client._clean_vtt(vtt)
    assert result.count("Tekrar satir") == 1


def test_clean_json3_parses_segments():
    client = _make_client()
    data = {
        "events": [
            {"segs": [{"utf8": "Merhaba "}]},
            {"segs": [{"utf8": "dunya"}]},
        ]
    }
    result = client._clean_json3(json.dumps(data))
    assert "Merhaba" in result
    assert "dunya" in result


def test_clean_json3_invalid_json():
    client = _make_client()
    result = client._clean_json3("bu json degil{{{")
    assert result == ""
