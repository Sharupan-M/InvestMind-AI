"""Tests for saving and loading research runs (in-memory database)."""

import pytest

from app.services.research_store import (
    ResearchRunNotFoundError,
    get_run,
    list_runs,
    save_report,
)


def test_save_and_load_round_trip(db, research_report):
    saved = save_report(db, research_report)

    assert saved.id == 1
    assert saved.created_at.tzinfo is not None
    loaded = get_run(db, saved.id)
    assert loaded.report == research_report  # nothing lost on the way


def test_saved_report_keeps_the_numbers_the_agents_saw(db, research_report):
    saved = save_report(db, research_report)
    roe = get_run(db, saved.id).report.analysis.get_metric("roe@FY2024/25")
    assert roe.value == 25.0


def test_list_runs_newest_first_and_filtered_by_ticker(db, research_report):
    first = save_report(db, research_report)
    second = save_report(db, research_report)
    other = research_report.model_copy(deep=True)
    other.analysis.ticker = "OTHER"
    save_report(db, other)

    runs = list_runs(db, "testco")
    assert [r.id for r in runs] == [second.id, first.id]
    assert runs[0].verdict == "insufficient_evidence"
    assert runs[0].confidence == "low"
    assert runs[0].data_status == "verified"


def test_list_runs_respects_limit(db, research_report):
    for _ in range(3):
        save_report(db, research_report)
    assert len(list_runs(db, "TESTCO", limit=2)) == 2


def test_unknown_company_has_empty_history(db):
    assert list_runs(db, "NOPE") == []


def test_missing_run_raises(db):
    with pytest.raises(ResearchRunNotFoundError):
        get_run(db, 999)


def test_runs_saved_before_headlines_still_load(research_report):
    # Older saved JSON has no "headline" or "takeaways" fields.
    import json

    from app.schemas.research import ResearchReport
    data = json.loads(research_report.model_dump_json())
    data["judge"].pop("takeaways")
    for point in data["bull"]["points"] + data["bear"]["points"]:
        point.pop("headline")
    report = ResearchReport.model_validate(data)
    assert report.judge.takeaways == []


def test_runs_saved_before_news_still_load(research_report):
    import json

    from app.schemas.research import ResearchReport
    data = json.loads(research_report.model_dump_json())
    data.pop("news", None)
    for point in data["bull"]["points"]:
        point.pop("news", None)
    report = ResearchReport.model_validate(data)
    assert report.news is None
    assert all(point.news == [] for point in report.bull.points)
