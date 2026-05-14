"""GeminiAgent testleri (mock client)."""
from __future__ import annotations

from src.ai_agent import GeminiAgent

PROMPTS = {
    "analyze_video": "{title} | {channel} | {transcript}",
    "synthesize_report": "{data_str}",
}


def test_analyze_video_returns_dict(mock_gemini_client):
    agent = GeminiAgent(api_key="fake", prompts=PROMPTS)
    result = agent.analyze_video("title", "channel", "transcript")
    assert isinstance(result, dict)
    assert "summary" in result


def test_analyze_video_truncates_long_transcript(mock_gemini_client):
    agent = GeminiAgent(api_key="fake", prompts=PROMPTS)
    long_transcript = "x" * 50000
    agent.analyze_video("title", "channel", long_transcript)
    call_args = mock_gemini_client.models.generate_content.call_args
    sent_prompt = call_args.kwargs["contents"]
    assert "[Transkript kısaltıldı]" in sent_prompt
    assert len(sent_prompt) < 50100


def test_synthesize_daily_report(mock_gemini_client):
    agent = GeminiAgent(api_key="fake", prompts=PROMPTS)
    result = agent.synthesize_daily_report([{"summary": "a"}])
    assert isinstance(result, dict)


def test_get_available_model_falls_back():
    agent = GeminiAgent.__new__(GeminiAgent)
    agent.model_name = "gemini-2.5-flash"
    agent.exhausted_models = {"gemini-2.5-flash"}
    available = agent._get_available_model()
    assert available == "gemini-2.5-flash-lite"


def test_get_available_model_all_exhausted():
    agent = GeminiAgent.__new__(GeminiAgent)
    agent.model_name = "gemini-2.5-flash"
    agent.exhausted_models = {
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
    }
    assert agent._get_available_model() is None


def test_parse_retry_delay_in_format():
    assert GeminiAgent._parse_retry_delay("retry in 30.5 seconds") == 30.5


def test_parse_retry_delay_dict_format():
    assert GeminiAgent._parse_retry_delay("retryDelay: '60s'") == 60.0


def test_parse_retry_delay_none():
    assert GeminiAgent._parse_retry_delay("hata mesaji") is None


# --- _classify_error ----------------------------------------------------


def _bare_agent() -> GeminiAgent:
    """genai.Client baglantisi olmayan minimal agent (sadece classify icin)."""
    agent = GeminiAgent.__new__(GeminiAgent)
    agent.model_name = "gemini-2.5-flash"
    agent.exhausted_models = set()
    agent._request_count = 0
    return agent


def test_classify_error_permanent_api_key_invalid():
    agent = _bare_agent()
    err = (
        "400 INVALID_ARGUMENT. {'error': {'code': 400, "
        "'message': 'API key not valid. Please pass a valid API key.', "
        "'reason': 'API_KEY_INVALID'}}"
    )
    state, wait = agent._classify_error(err)
    assert state == "PERMANENT"
    assert wait is None


def test_classify_error_permanent_unauthenticated():
    agent = _bare_agent()
    state, _ = agent._classify_error("UNAUTHENTICATED: missing credentials")
    assert state == "PERMANENT"


def test_classify_error_permanent_403():
    agent = _bare_agent()
    state, _ = agent._classify_error("HTTP 403 Forbidden")
    assert state == "PERMANENT"


def test_classify_error_transient_network():
    agent = _bare_agent()
    state, wait = agent._classify_error("Connection reset by peer")
    assert state == "TRANSIENT"
    assert wait is None


def test_classify_error_daily_quota():
    agent = _bare_agent()
    err = "429 RESOURCE_EXHAUSTED quota: PerDay limit"
    state, _ = agent._classify_error(err)
    assert state == "DAILY_QUOTA"


def test_classify_error_minute_quota():
    agent = _bare_agent()
    err = "429 RESOURCE_EXHAUSTED retryDelay: '30s'"
    state, wait = agent._classify_error(err)
    assert state == "MINUTE_QUOTA"
    assert wait == 30.0


def test_classify_error_exhausted_long_delay():
    agent = _bare_agent()
    err = "429 RESOURCE_EXHAUSTED retryDelay: '900s'"
    state, _ = agent._classify_error(err)
    assert state == "EXHAUSTED"


# --- _generate_with_retry (PERMANENT fail-fast) -------------------------


class _RaisingClient:
    """Her cagride API_KEY_INVALID firlatan dummy genai client."""

    class _Models:
        def __init__(self) -> None:
            self.calls = 0

        def generate_content(self, **_kwargs):
            self.calls += 1
            raise RuntimeError(
                "400 INVALID_ARGUMENT. API key not valid. "
                "{'reason': 'API_KEY_INVALID'}"
            )

    def __init__(self) -> None:
        self.models = _RaisingClient._Models()


def test_permanent_fails_fast_no_retry_no_fallback():
    """PERMANENT: tum modeller bloklanir, ilk denemede None doner."""
    agent = GeminiAgent.__new__(GeminiAgent)
    agent.model_name = "gemini-2.5-flash"
    agent.prompts = PROMPTS
    agent.exhausted_models = set()
    agent._request_count = 0
    agent.client = _RaisingClient()

    result = agent._generate_with_retry("dummy prompt")

    assert result is None
    assert agent.client.models.calls == 1
    assert "gemini-2.5-flash" in agent.exhausted_models
    assert "gemini-2.5-flash-lite" in agent.exhausted_models
    assert "gemini-2.0-flash" in agent.exhausted_models
