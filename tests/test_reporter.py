"""Reporter modulu testleri."""
from __future__ import annotations

import re

from src.reporter import Reporter, _tr_today


def test_tr_today_format():
    today = _tr_today()
    assert re.match(r"^\d{2} \w+ \d{4}$", today)
    assert any(
        ay in today
        for ay in [
            "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
            "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
        ]
    )


def test_create_markdown_report_basic(sample_analysis):
    analyses = [
        {
            "title": "Test Video",
            "channel": "Test CH",
            "url": "https://youtube.com/watch?v=abc",
            "score": sample_analysis["importance_score"],
            "analysis": sample_analysis,
        }
    ]
    md = Reporter.create_markdown_report("Bugun onemli gelismeler.", analyses)
    assert "Gunluk YouTube Istihbarat Raporu" in md or "Günlük YouTube" in md
    assert "Bugun onemli" in md
    assert "Test Video" in md
    assert "Iddia 1" in md


def test_create_markdown_report_empty_analyses():
    md = Reporter.create_markdown_report("Bos gun.", [])
    assert "Bos gun." in md
    assert "Incelenen Videolar" in md or "İncelenen Videolar" in md


def test_create_markdown_report_sorts_by_score():
    analyses = [
        {
            "title": "Low",
            "channel": "CH",
            "url": "https://youtube.com/watch?v=low",
            "score": 3,
            "analysis": {"summary": "Dusuk", "importance_score": 3, "key_claims": []},
        },
        {
            "title": "High",
            "channel": "CH",
            "url": "https://youtube.com/watch?v=high",
            "score": 9,
            "analysis": {"summary": "Yuksek", "importance_score": 9, "key_claims": []},
        },
    ]
    md = Reporter.create_markdown_report("Sentez.", analyses)
    assert md.index("High") < md.index("Low")
