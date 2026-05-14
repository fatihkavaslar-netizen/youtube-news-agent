"""Google Gemini istemcisi — fallback model + retry + rate-limit yönetimi."""
from __future__ import annotations

import json
import logging
import re
import time

from google import genai
from google.genai import types

FALLBACK_MODELS: list[str] = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]


class GeminiAgent:
    def __init__(
        self,
        api_key: str,
        prompts: dict[str, str],
        model_name: str = "gemini-2.5-flash",
        timeout_s: int = 60,
    ) -> None:
        http_options = types.HttpOptions(timeout=timeout_s * 1000)  # ms
        self.client = genai.Client(api_key=api_key, http_options=http_options)
        self.model_name = model_name
        self.prompts = prompts
        self.exhausted_models: set[str] = set()
        self._request_count = 0

    def analyze_video(
        self, title: str, channel: str, transcript: str
    ) -> dict | None:
        """Tek videonun transkriptini analiz eder; başarısızsa None döner."""
        max_chars = 30000
        if len(transcript) > max_chars:
            transcript = transcript[:max_chars] + "\n... [Transkript kısaltıldı]"

        prompt = self.prompts["analyze_video"].format(
            title=title, channel=channel, transcript=transcript
        )
        return self._generate_with_retry(prompt)

    def synthesize_daily_report(self, analyses: list[dict]) -> dict | None:
        """Tüm analizleri birleştirip günün büyük resmini üretir."""
        data_str = json.dumps(analyses, ensure_ascii=False, indent=2)
        prompt = self.prompts["synthesize_report"].format(data_str=data_str)
        return self._generate_with_retry(prompt)

    def _get_available_model(self) -> str | None:
        """Sırayla mevcut/fallback modelinden henüz tükenmemiş olanı döndürür."""
        if self.model_name not in self.exhausted_models:
            return self.model_name

        for model in FALLBACK_MODELS:
            if model not in self.exhausted_models:
                logging.info("Model değiştirildi: %s → %s", self.model_name, model)
                return model

        logging.error("Tüm modellerin kotası doldu!")
        return None

    # --- Internal helpers (state machine -------------------------------------

    def _call_model(self, model: str, prompt: str) -> dict:
        """Tek Gemini cagrisi yapar; basarili JSON dict doner."""
        if self._request_count > 0:
            time.sleep(2)
        response = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        self._request_count += 1
        logging.info("Gemini başarılı (%s, istek #%d)", model, self._request_count)
        return json.loads(response.text)

    def _classify_error(self, error_str: str) -> tuple[str, float | None]:
        """API hatasini siniflandirir.

        Returns:
            (state, wait_s)  state ∈ {"PERMANENT", "DAILY_QUOTA",
                                       "MINUTE_QUOTA", "EXHAUSTED",
                                       "TRANSIENT"}

        PERMANENT, retry/fallback ile duzelmeyecek hatalari isaretler:
        bozuk API key (HTTP 400 + API_KEY_INVALID), yetkisiz erisim
        (401/403), izin reddi (PERMISSION_DENIED). Bu durumda butun
        modeller ayni anahtari paylastigi icin fallback denemek bos
        zaman ve gereksiz API quota tuketir.
        """
        permanent_markers = (
            "API_KEY_INVALID",
            "API key not valid",
            "PERMISSION_DENIED",
            "UNAUTHENTICATED",
        )
        if any(marker in error_str for marker in permanent_markers):
            return ("PERMANENT", None)
        if " 401 " in error_str or " 403 " in error_str:
            return ("PERMANENT", None)
        if "429" not in error_str and "RESOURCE_EXHAUSTED" not in error_str:
            return ("TRANSIENT", None)
        if "PerDay" in error_str:
            return ("DAILY_QUOTA", None)
        delay = self._parse_retry_delay(error_str)
        if delay is not None and delay < 120:
            return ("MINUTE_QUOTA", delay)
        return ("EXHAUSTED", None)

    def _generate_with_retry(self, prompt: str, retries: int = 3) -> dict | None:
        """State machine ile Gemini çağrısı: DAILY/MINUTE/EXHAUSTED/TRANSIENT."""
        for attempt in range(retries):
            model = self._get_available_model()
            if model is None:
                logging.error(
                    "Kullanılabilir model kalmadı. Lütfen daha sonra tekrar deneyin."
                )
                return None

            try:
                return self._call_model(model, prompt)
            except json.JSONDecodeError:
                logging.error(
                    "Gemini JSON parse hatası [%s] (Deneme %d/%d)",
                    model, attempt + 1, retries,
                )
                if attempt < retries - 1:
                    time.sleep(5 * (attempt + 1))
                continue
            except Exception as e:  # google-genai exception sınıfları export etmiyor
                state, wait = self._classify_error(str(e))
                logging.error(
                    "Gemini Hatası [%s] state=%s (Deneme %d/%d): %s",
                    model, state, attempt + 1, retries, e,
                )

                if state == "PERMANENT":
                    self.exhausted_models.add(model)
                    self.exhausted_models.update(FALLBACK_MODELS)
                    logging.error(
                        "Gemini PERMANENT hata - tum modeller iptal edildi "
                        "(API key/auth gecersiz). Fallback ve retry atlandi."
                    )
                    return None
                if state == "DAILY_QUOTA":
                    self.exhausted_models.add(model)
                    logging.warning("Model günlük kota doldu: %s", model)
                elif state == "MINUTE_QUOTA":
                    logging.info("Dakikalık limit - %.0fs bekleniyor...", wait or 0)
                    time.sleep((wait or 0) + 2)
                elif state == "EXHAUSTED":
                    self.exhausted_models.add(model)
                    logging.warning("Model uzun süreli kota: %s", model)
                else:  # TRANSIENT
                    if attempt < retries - 1:
                        backoff = 5 * (attempt + 1)
                        logging.info("%d saniye bekleniyor...", backoff)
                        time.sleep(backoff)
        return None

    @staticmethod
    def _parse_retry_delay(error_str: str) -> float | None:
        """API hatasından önerilen bekleme süresini çıkartır."""
        match = re.search(r"retry in (\d+\.?\d*)", error_str, re.IGNORECASE)
        if match:
            return float(match.group(1))
        match = re.search(r"retryDelay.*?'(\d+)s'", error_str)
        if match:
            return float(match.group(1))
        return None
