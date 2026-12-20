"""
Tests for the research endpoints. The real Gemini client and the real
database are replaced through FastAPI's dependency_overrides: a fake LLM
and an in-memory database (the `db` fixture from conftest.py).
"""

import pytest
from fastapi.testclient import TestClient

from app.agents.llm_client import LLMNotConfiguredError, LLMRequestError, LLMResponseError
from app.config import settings
from app.database import get_db
from app.main import app
from app.routes.companies import get_llm
from app.schemas.agents import AnalystCase, CasePoint, JudgeDecision, JudgeFindingDraft
from app.schemas.news import SearchSupport, WebSearchResult, WebSource

client = TestClient(app)


class FakeLLM:
    """Answers the Bull, then the Bear, then the Judge."""

    last_model_used = "fake-model"

    def __init__(self):
        self.answers = [
            AnalystCase(summary="Up.", caveats=[], points=[
                CasePoint(headline="Test point", claim="Revenue grew.", evidence_ids=["revenue_growth@FY2024/25"])]),
            AnalystCase(summary="Down.", caveats=[], points=[
                CasePoint(headline="Test point", claim="Liquidity fell.", evidence_ids=["current_ratio@FY2024/25"])]),
            JudgeDecision(
                verdict="balanced", confidence="medium",
                confidence_explanation="Two years only.", summary="Mixed.",
                takeaways=["Both cases hold up."],
                bull_assessment="Fair.", bear_assessment="Fair.",
                key_findings=[JudgeFindingDraft(headline="Test finding", finding="Revenue grew.", favours="bull",
                                                evidence_ids=["revenue_growth@FY2024/25"])],
                open_questions=[], outlook="hold", outlook_reasoning="Test.",
                before_investing=["Test check."],
            ),
        ]

    def generate_structured(self, *, system_instruction, prompt, response_model):
        return self.answers.pop(0)

    def search_web(self, *, system_instruction, prompt):
        return NEWS_RESULT


# One news line, backed by one source page.
NEWS_LINE = "- [COMPANY] 2026-11-12: Test Company opened a new factory."
NEWS_RESULT = WebSearchResult(
    text=NEWS_LINE,
    sources=[WebSource(title="Factory opens", domain="example.lk", uri="https://example.lk/a")],
    supports=[SearchSupport(text=NEWS_LINE, source_indices=[0])],
)


class FailingLLM:
    last_model_used = None

    def __init__(self, error):
        self.error = error

    def generate_structured(self, **kwargs):
        raise self.error

    def search_web(self, **kwargs):
        raise self.error


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch, standard_company, db):
    (tmp_path / "TESTCO.json").write_text(standard_company.model_dump_json())
    monkeypatch.setattr(settings, "companies_dir", tmp_path)
    app.dependency_overrides[get_db] = lambda: db
    yield
    app.dependency_overrides.clear()


def use_llm(llm):
    app.dependency_overrides[get_llm] = lambda: llm


def test_research_returns_all_three_reports():
    use_llm(FakeLLM())
    response = client.post("/api/companies/TESTCO/research")

    assert response.status_code == 200
    saved = response.json()
    assert saved["id"] == 1
    body = saved["report"]
    assert body["analysis"]["ticker"] == "TESTCO"
    assert body["bull"]["points"][0]["claim"] == "Revenue grew."
    assert body["bear"]["points"][0]["evidence"][0]["id"] == "current_ratio@FY2024/25"
    assert body["judge"]["verdict"] == "balanced"
    assert body["judge"]["model_used"] == "fake-model"


def test_research_unknown_ticker_returns_404():
    use_llm(FakeLLM())
    assert client.post("/api/companies/NOPE/research").status_code == 404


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


def test_research_is_saved_and_listed_in_history():
    use_llm(FakeLLM())
    run_id = client.post("/api/companies/TESTCO/research").json()["id"]

    history = client.get("/api/companies/testco/research")
    assert history.status_code == 200
    assert history.json()[0]["id"] == run_id
    assert history.json()[0]["verdict"] == "balanced"
    assert history.json()[0]["model_used"] == "fake-model"


def test_saved_report_can_be_read_back_without_ai():
    use_llm(FakeLLM())
    created = client.post("/api/companies/TESTCO/research").json()

    use_llm(FailingLLM(LLMRequestError("must not be called")))
    response = client.get(f"/api/research/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_failed_research_is_not_saved():
    use_llm(FailingLLM(LLMRequestError("down")))
    client.post("/api/companies/TESTCO/research")
    assert client.get("/api/companies/TESTCO/research").json() == []


def test_history_for_unknown_ticker_returns_404():
    assert client.get("/api/companies/NOPE/research").status_code == 404


def test_missing_saved_research_returns_404():
    response = client.get("/api/research/999")
    assert response.status_code == 404
    assert "999" in response.json()["detail"]


def test_news_is_saved_with_the_run():
    use_llm(FakeLLM())
    run_id = client.post("/api/companies/TESTCO/research").json()["id"]
    saved = client.get(f"/api/research/{run_id}").json()
    assert saved["report"]["news"]["status"] == "found"
    item = saved["report"]["news"]["items"][0]
    assert item["text"] == "Test Company opened a new factory."
    assert item["sources"][0]["uri"] == "https://example.lk/a"


def test_company_news_comes_from_the_latest_run_with_news():
    assert client.get("/api/companies/TESTCO/news").json() is None  # no run yet

    use_llm(FakeLLM())
    run_id = client.post("/api/companies/TESTCO/research").json()["id"]

    news = client.get("/api/companies/TESTCO/news").json()
    assert news["run_id"] == run_id
    assert news["news"]["items"][0]["id"] == "news:1"

    feed = client.get("/api/news").json()
    assert [entry["ticker"] for entry in feed] == ["TESTCO"]


def test_news_for_an_unknown_company_is_404():
    assert client.get("/api/companies/NOPE/news").status_code == 404
