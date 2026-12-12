"""
Tests for POST /api/companies/{ticker}/research. The real Gemini client is
replaced with fakes through FastAPI's dependency_overrides, so no API call
is made.
"""

import pytest
from fastapi.testclient import TestClient

from app.agents.llm_client import LLMNotConfiguredError, LLMRequestError, LLMResponseError
from app.config import settings
from app.main import app
from app.routes.companies import get_llm
from app.schemas.agents import AnalystCase, CasePoint, JudgeDecision, JudgeFindingDraft

client = TestClient(app)


class FakeLLM:
    """Answers the Bull, then the Bear, then the Judge."""

    last_model_used = "fake-model"

    def __init__(self):
        self.answers = [
            AnalystCase(summary="Up.", caveats=[], points=[
                CasePoint(claim="Revenue grew.", evidence_ids=["revenue_growth@FY2024/25"])]),
            AnalystCase(summary="Down.", caveats=[], points=[
                CasePoint(claim="Liquidity fell.", evidence_ids=["current_ratio@FY2024/25"])]),
            JudgeDecision(
                verdict="balanced", confidence="medium",
                confidence_explanation="Two years only.", summary="Mixed.",
                bull_assessment="Fair.", bear_assessment="Fair.",
                key_findings=[JudgeFindingDraft(finding="Revenue grew.", favours="bull",
                                                evidence_ids=["revenue_growth@FY2024/25"])],
                open_questions=[],
            ),
        ]

    def generate_structured(self, *, system_instruction, prompt, response_model):
        return self.answers.pop(0)


class FailingLLM:
    last_model_used = None

    def __init__(self, error):
        self.error = error

    def generate_structured(self, **kwargs):
        raise self.error


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch, standard_company):
    (tmp_path / "TESTCO.json").write_text(standard_company.model_dump_json())
    monkeypatch.setattr(settings, "companies_dir", tmp_path)
    yield
    app.dependency_overrides.clear()


def use_llm(llm):
    app.dependency_overrides[get_llm] = lambda: llm


def test_research_returns_all_three_reports():
    use_llm(FakeLLM())
    response = client.post("/api/companies/TESTCO/research")

    assert response.status_code == 200
    body = response.json()
    assert body["analysis"]["ticker"] == "TESTCO"
    assert body["bull"]["points"][0]["claim"] == "Revenue grew."
    assert body["bear"]["points"][0]["evidence"][0]["id"] == "current_ratio@FY2024/25"
    assert body["judge"]["verdict"] == "balanced"
    assert body["judge"]["model_used"] == "fake-model"


def test_research_unknown_ticker_returns_404():
    use_llm(FakeLLM())
    assert client.post("/api/companies/NOPE/research").status_code == 404


def test_research_needs_post():
    assert client.get("/api/companies/TESTCO/research").status_code == 405


@pytest.mark.parametrize("error, status, text", [
    (LLMNotConfiguredError("GEMINI_API_KEY is not set"), 503, "not configured"),
    (LLMRequestError("gemini-x: 503 overloaded"), 502, "try again in a minute"),
    (LLMResponseError("bad JSON"), 502, "unusable answer"),
])
def test_gemini_errors_become_clear_http_errors(error, status, text):
    use_llm(FailingLLM(error))
    response = client.post("/api/companies/TESTCO/research")

    assert response.status_code == status
    assert text in response.json()["detail"]
    assert "gemini-x" not in response.json()["detail"]  # details stay in the log
