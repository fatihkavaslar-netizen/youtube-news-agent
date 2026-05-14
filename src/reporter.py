"""Markdown rapor üretimi (locale bağımsız)."""
from __future__ import annotations

from datetime import datetime
from typing import Any

_TR_AYLAR = {
    1: "Ocak", 2: "Şubat", 3: "Mart", 4: "Nisan",
    5: "Mayıs", 6: "Haziran", 7: "Temmuz", 8: "Ağustos",
    9: "Eylül", 10: "Ekim", 11: "Kasım", 12: "Aralık",
}


def _tr_today() -> str:
    """Bugünün tarihini 'GG Ay YYYY' Türkçe biçiminde döndürür."""
    now = datetime.now()
    return f"{now.day:02d} {_TR_AYLAR[now.month]} {now.year}"


class Reporter:
    @staticmethod
    def create_markdown_report(
        synthesis_text: str, video_analyses: list[dict[str, Any]]
    ) -> str:
        """Sentez metnini ve video analizlerini Markdown rapora dönüştürür."""
        today = _tr_today()

        md = "# 📅 Günlük YouTube İstihbarat Raporu\n"
        md += f"_{today}_\n\n"

        md += "## 🌍 Günün Büyük Resmi\n"
        md += synthesis_text + "\n\n"

        md += "---\n\n"
        md += "## 📹 İncelenen Videolar (Önem Sırasına Göre)\n\n"

        sorted_videos = sorted(
            video_analyses,
            key=lambda x: x.get("analysis", {}).get("importance_score", 0),
            reverse=True,
        )

        for item in sorted_videos:
            analysis = item["analysis"]
            md += f"### [{item['score']}] {item['title']} ({item['channel']})\n"
            md += f"**Özet:** {analysis.get('summary')}\n\n"

            if analysis.get("key_claims"):
                md += "**Öne Çıkan İddialar:**\n"
                for claim in analysis.get("key_claims")[:3]:
                    md += f"* {claim}\n"
            md += f"\n[Video Linki]({item['url']})\n\n"

        return md
