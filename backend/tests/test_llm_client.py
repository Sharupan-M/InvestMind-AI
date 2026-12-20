"""
Tests for the Gemini client, using a fake instead of the real API.

Why a fake: real calls are slow, cost quota, need internet and give
different answers each time. The fake returns exactly what each test needs,
including errors that are hard to trigger for real (overloaded model,
network failure, broken JSON).
"""

from types import SimpleNamespace

import httpx
import httpx2
import pytest
from google.genai import errors
from pydantic import BaseModel

from app.agents.llm_client import (
    GeminiClient,
    LLMNotConfiguredError,
    LLMRequestError,
    LLMResponseError,
)
from app.config import settings


class Answer(BaseModel):
    answer: int
    explanation: str


def fake_response(text, finish_reason="STOP"):
    """Something shaped like a Gemini response: .text and .candidates."""
    candidate = SimpleNamespace(finish_reason=SimpleNamespace(name=finish_reason))
    return SimpleNamespace(text=text, candidates=[candidate])


def api_error(code, message="error"):
    return errors.APIError(code, {"error": {"code": code, "message": message}})


class FakeGenai:
    """Stands in for genai.Client. `outcomes` maps model name -> what happens:
    a response to return, or an exception to raise."""

    def __init__(self, outcomes):
        self.outcomes = outcomes
        self.calls = []  # every request, so tests can inspect them
        self.models = self  # the real client is used as client.models.generate_content

    def generate_content(self, *, model, contents, config):
        self.calls.append({"model": model, "contents": contents, "config": config})
        outcome = self.outcomes[model]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


@pytest.fixture(autouse=True)
def no_settings_from_env(monkeypatch):
    """Make tests independent of whatever is in your real .env file."""
    monkeypatch.setattr(settings, "gemini_api_key", None)
    monkeypatch.setattr(settings, "gemini_model", None)
    monkeypatch.setattr(settings, "gemini_fallback_model", None)


def make_client(outcomes, fallback=None):
    fake = FakeGenai(outcomes)
    client = GeminiClient(model="main-model", fallback_model=fallback, client=fake)
    return client, fake


def ask(client):
    return client.generate_structured(
        system_instruction="You are a calculator.",
        prompt="What is 17 + 25?",
        response_model=Answer,
    )


# --- Successful calls -------------------------------------------------------

def test_returns_a_validated_pydantic_object():
    client, _ = make_client({"main-model": fake_response('{"answer": 42, "explanation": "17+25"}')})

    result = ask(client)

    assert isinstance(result, Answer)
    assert result.answer == 42
    assert client.last_model_used == "main-model"


def test_sends_instructions_and_schema_to_gemini():
    client, fake = make_client({"main-model": fake_response('{"answer": 1, "explanation": "x"}')})

    ask(client)

    config = fake.calls[0]["config"]
    assert fake.calls[0]["contents"] == "What is 17 + 25?"
    assert config.system_instruction == "You are a calculator."
    assert config.response_mime_type == "application/json"
    assert config.response_schema is Answer
    assert config.temperature == 0.2


# --- Bad responses -----------------------------------------------------------

def test_invalid_json_raises_response_error():
    client, _ = make_client({"main-model": fake_response('{"answer": "forty-two"}')})
    with pytest.raises(LLMResponseError, match="did not match Answer"):
        ask(client)


def test_empty_reply_reports_the_finish_reason():
    client, _ = make_client({"main-model": fake_response(None, finish_reason="SAFETY")})
    with pytest.raises(LLMResponseError, match="SAFETY"):
        ask(client)


# --- Request failures and fallback --------------------------------------------

def test_overloaded_model_falls_back():
    client, fake = make_client(
        {"main-model": api_error(503, "high demand"),
         "backup-model": fake_response('{"answer": 42, "explanation": "ok"}')},
        fallback="backup-model",
    )

    assert ask(client).answer == 42
    assert [c["model"] for c in fake.calls] == ["main-model", "backup-model"]
    assert client.last_model_used == "backup-model"


def test_after_a_failure_the_rest_of_the_run_uses_the_fallback():
    client, fake = make_client(
        {"main-model": api_error(503, "high demand"),
         "backup-model": fake_response('{"answer": 42, "explanation": "ok"}')},
        fallback="backup-model",
    )
    ask(client)
    ask(client)  # e.g. the Bear Analyst after the Bull Analyst
    assert [c["model"] for c in fake.calls] == ["main-model", "backup-model", "backup-model"]


def test_main_model_is_kept_while_it_works():
    client, fake = make_client(
        {"main-model": fake_response('{"answer": 42, "explanation": "ok"}')},
        fallback="backup-model",
    )
    ask(client)
    ask(client)
    assert [c["model"] for c in fake.calls] == ["main-model", "main-model"]


def test_retired_model_falls_back():
    client, _ = make_client(
        {"main-model": api_error(404, "no longer available"),
         "backup-model": fake_response('{"answer": 1, "explanation": "ok"}')},
        fallback="backup-model",
    )
    assert ask(client).answer == 1


def test_bad_api_key_does_not_try_the_fallback():
    client, fake = make_client(
        {"main-model": api_error(401, "API key not valid"),
         "backup-model": fake_response('{"answer": 1, "explanation": "ok"}')},
        fallback="backup-model",
    )
    with pytest.raises(LLMRequestError, match="API key not valid"):
        ask(client)
    assert len(fake.calls) == 1


@pytest.mark.parametrize("timeout_error", [httpx.ReadTimeout, httpx2.ReadTimeout])
def test_timeout_falls_back(timeout_error):
    # The SDK may use httpx or its fork httpx2; both must trigger the fallback.
    client, fake = make_client(
        {"main-model": timeout_error("too slow"),
         "backup-model": fake_response('{"answer": 42, "explanation": "ok"}')},
        fallback="backup-model",
    )
    assert ask(client).answer == 42
    assert client.last_model_used == "backup-model"


def test_network_error_is_wrapped():
    client, _ = make_client({"main-model": ConnectionError("no internet")},
                            fallback="backup-model")
    with pytest.raises(LLMRequestError, match="no internet"):
        ask(client)


def test_both_models_failing_reports_both():
    client, _ = make_client(
        {"main-model": api_error(503, "busy"), "backup-model": api_error(503, "also busy")},
        fallback="backup-model",
    )
    with pytest.raises(LLMRequestError, match="main-model.*backup-model"):
        ask(client)


# --- Configuration ----------------------------------------------------------------

def test_missing_api_key_is_reported_clearly():
    with pytest.raises(LLMNotConfiguredError, match="GEMINI_API_KEY"):
        GeminiClient(model="main-model")


def test_missing_model_is_reported_clearly():
    with pytest.raises(LLMNotConfiguredError, match="GEMINI_MODEL"):
        GeminiClient(api_key="test-key")


# ---- Google Search grounding -------------------------------------------------

def grounded_response(text):
    web = lambda title, uri: SimpleNamespace(web=SimpleNamespace(title=title, domain="news.lk", uri=uri))
    metadata = SimpleNamespace(
        grounding_chunks=[web("A", "https://news.lk/a"), SimpleNamespace(web=None),
                          web("B", "https://news.lk/b")],
        grounding_supports=[SimpleNamespace(segment=SimpleNamespace(text="line two"),
                                            grounding_chunk_indices=[2])],
        web_search_queries=["test company news"],
    )
    candidate = SimpleNamespace(finish_reason=SimpleNamespace(name="STOP"),
                                grounding_metadata=metadata)
    return SimpleNamespace(text=text, candidates=[candidate])


def test_search_web_turns_on_google_search_and_keeps_sources_in_order():
    client, fake = make_client({"main-model": grounded_response("line one\nline two")})

    result = client.search_web(system_instruction="Find news.", prompt="Test Co")

    assert fake.calls[0]["config"].tools[0].google_search is not None
    assert result.queries == ["test company news"]
    # The non-web chunk keeps its place, so index 2 still points at "B".
    assert [s.uri for s in result.sources] == ["https://news.lk/a", "", "https://news.lk/b"]
    assert result.supports[0].source_indices == [2]


def test_search_web_without_grounding_returns_text_only():
    client, _ = make_client({"main-model": fake_response("NONE")})
    result = client.search_web(system_instruction="Find news.", prompt="Test Co")
    assert result.text == "NONE"
    assert result.sources == []


def test_quota_errors_on_every_model_raise_a_quota_error():
    from app.agents.llm_client import LLMQuotaError
    client, _ = make_client({"main-model": api_error(429, "quota"),
                             "backup-model": api_error(429, "quota")}, fallback="backup-model")
    with pytest.raises(LLMQuotaError):
        ask(client)


def test_quota_error_gives_a_clear_message():
    from app.agents.llm_client import LLMQuotaError
    from app.errors import describe_error
    status, message = describe_error(LLMQuotaError("429"))
    assert status == 429 and "usage limit" in message
