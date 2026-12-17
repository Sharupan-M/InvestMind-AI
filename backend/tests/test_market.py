"""Tests for the Market Researcher, the index history and the market API."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.agents.llm_client import LLMQuotaError
from app.agents.market import parse_market_result
from app.database import get_db, get_session_factory
from app.main import app
from app.routes.companies import get_llm
from app.schemas.market import IndexReading, MarketBrief, MarketState
from app.schemas.news import SearchSupport, WebSearchResult, WebSource
from app.services import market_service

SOURCE = WebSource(title="Index", domain="cse.lk", uri="https://cse.lk/x")


def result(lines, sourced=None):
    sourced = sourced if sourced is not None else [True] * len(lines)
    return WebSearchResult(
        text="\n".join(lines), sources=[SOURCE],
        supports=[SearchSupport(text=line, source_indices=[0])
                  for line, ok in zip(lines, sourced) if ok])


# ---- Parsing --------------------------------------------------------------

def test_index_lines_are_parsed_with_commas_and_missing_changes():
    brief = parse_market_result(result([
        "- [INDEX] ASPI | 2026-12-17 | 20,998.53 | -0.63 | -0.003%",
        "- [INDEX] S&P SL20 | 2026-12-17 | 6050.10 | n/a | n/a",
    ]))
    aspi, sl20 = brief.indices
    assert (aspi.index, aspi.date, aspi.value, aspi.change, aspi.change_percent) == \
        ("ASPI", "2026-12-17", 20998.53, -0.63, -0.003)
    assert sl20.index == "S&P SL20" and sl20.change is None


def test_news_lines_keep_date_topic_and_text():
    brief = parse_market_result(result([
        "- [NEWS] 2026-12-16 | banking | Banks reported higher profits.",
        "- [NEWS] undated | weather | Something else happened.",
    ]))
    assert brief.news[0].id == "market:1" and brief.news[0].topic == "banking"
    assert brief.news[1].date is None and brief.news[1].topic == "other"


def test_lines_without_a_source_and_impossible_values_are_dropped():
    brief = parse_market_result(result([
        "- [INDEX] ASPI | 2026-12-17 | 20998.53 | 1 | 0.1",
        "- [NEWS] 2026-12-16 | market | No source for this.",
        "- [INDEX] S&P SL20 | 2026-12-17 | -5 | 1 | 1",
    ], sourced=[False, False, True]))
    assert brief.indices == [] and brief.news == []


def test_history_keeps_one_point_per_day_with_the_latest_value():
    def brief(day, value):
        return MarketBrief(searched_at=datetime.now(UTC), indices=[
            IndexReading(index="ASPI", date=day, value=value, sources=[SOURCE])])
    history = market_service.index_history([brief("2026-12-16", 100), brief("2026-12-17", 101),
                                            brief("2026-12-17", 102)])
    assert [(p.date, p.value) for p in history["ASPI"]] == [("2026-12-16", 100), ("2026-12-17", 102)]


def test_refresh_is_due_when_old_and_not_right_after_a_failure():
    market_service.reset_status()
    now = datetime.now(UTC)
    old = MarketState(brief=MarketBrief(searched_at=now - timedelta(hours=7)))
    fresh = MarketState(brief=MarketBrief(searched_at=now - timedelta(hours=1)))
    assert market_service.refresh_due(MarketState(), now)
    assert market_service.refresh_due(old, now)
    assert not market_service.refresh_due(fresh, now)
    market_service._status["last_failure"] = now - timedelta(minutes=5)
    assert not market_service.refresh_due(old, now)


# ---- API --------------------------------------------------------------------

client = TestClient(app)
LINES = ["- [INDEX] ASPI | 2026-12-17 | 20998.53 | -0.63 | -0.003",
         "- [NEWS] 2026-12-16 | market | The index closed slightly lower."]


class SearchLLM:
    last_model_used = "fake-model"

    def __init__(self, outcome):
        self.outcome = outcome
        self.calls = 0

    def search_web(self, **kwargs):
        self.calls += 1
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


@pytest.fixture(autouse=True)
def setup(db):
    market_service.reset_status()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_session_factory] = lambda: sessionmaker(bind=db.get_bind())
    yield
    app.dependency_overrides.clear()
    market_service.reset_status()


def use(llm):
    app.dependency_overrides[get_llm] = lambda: llm
    return llm


def test_first_visit_searches_and_the_next_visit_shows_the_result():
    llm = use(SearchLLM(result(LINES)))
    first = client.get("/api/market").json()
    assert first["brief"] is None and first["refreshing"] is True  # search started

    second = client.get("/api/market").json()  # the background search has finished
    assert second["brief"]["indices"][0]["value"] == 20998.53
    assert second["history"]["ASPI"] == [{"date": "2026-12-17", "value": 20998.53}]
    assert second["refreshing"] is False
    assert llm.calls == 1  # fresh data: no second search


def test_a_failed_search_is_reported_and_not_retried_at_once():
    llm = use(SearchLLM(LLMQuotaError("429")))
    client.get("/api/market")
    state = client.get("/api/market").json()
    assert "usage limit" in state["last_error"]
    assert llm.calls == 1


def test_refresh_button_searches_even_when_data_is_fresh():
    llm = use(SearchLLM(result(LINES)))
    client.get("/api/market")
    assert client.post("/api/market/refresh").status_code == 202
    assert llm.calls == 2
