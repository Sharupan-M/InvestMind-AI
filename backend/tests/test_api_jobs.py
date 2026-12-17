"""
Tests for analyses run as background jobs (live progress).

FastAPI's TestClient runs background tasks before the request returns, so
by the time client.post() answers, the job has finished and its steps can
be checked. The fake LLMs come from test_api_research.py.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from test_api_research import FailingLLM, FakeLLM

from app.agents.llm_client import LLMRequestError
from app.config import settings
from app.database import get_db, get_session_factory
from app.main import app
from app.routes.companies import get_llm
from app.services.research_jobs import clear_jobs, create_job

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch, standard_company, db):
    (tmp_path / "TESTCO.json").write_text(standard_company.model_dump_json())
    monkeypatch.setattr(settings, "companies_dir", tmp_path)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_session_factory] = lambda: sessionmaker(bind=db.get_bind())
    clear_jobs()
    yield
    app.dependency_overrides.clear()
    clear_jobs()


def use_llm(llm):
    app.dependency_overrides[get_llm] = lambda: llm


def test_job_runs_every_step_and_saves_the_report():
    use_llm(FakeLLM())
    started = client.post("/api/companies/TESTCO/research/jobs")
    assert started.status_code == 202
    job_id = started.json()["id"]

    job = client.get(f"/api/research/jobs/{job_id}").json()
    assert job["status"] == "done"
    assert job["error"] is None
    assert [s["key"] for s in job["steps"]] == ["metrics", "news", "bull", "bear", "judge", "save"]
    assert all(s["status"] == "done" for s in job["steps"])
    steps = {s["key"]: s for s in job["steps"]}
    assert steps["bull"]["actor"] == "Bull Analyst"
    assert steps["bull"]["detail"] == "1 point passed the citation check"
    assert steps["judge"]["detail"] == "Balanced, medium confidence"
    assert steps["news"]["detail"] == "Found 1 news item from 1 source"

    # The finished report is a normal saved run.
    saved = client.get(f"/api/research/{job['run_id']}").json()
    assert saved["report"]["judge"]["verdict"] == "balanced"
    assert client.get("/api/companies/TESTCO/research").json()[0]["id"] == job["run_id"]


def test_failed_job_reports_the_step_and_a_clear_message():
    use_llm(FailingLLM(LLMRequestError("503 overloaded")))
    job_id = client.post("/api/companies/TESTCO/research/jobs").json()["id"]

    job = client.get(f"/api/research/jobs/{job_id}").json()
    assert job["status"] == "failed"
    assert "overloaded" in job["error"]
    assert job["run_id"] is None
    status = {s["key"]: s["status"] for s in job["steps"]}
    # The news search failing does not stop the run; the Bull failing does.
    assert status == {"metrics": "done", "news": "done", "bull": "failed", "bear": "pending",
                      "judge": "pending", "save": "pending"}
    assert client.get("/api/companies/TESTCO/research").json() == []  # nothing saved


def test_unknown_ticker_fails_before_starting_a_job():
    response = client.post("/api/companies/NOPE/research/jobs")
    assert response.status_code == 404


def test_unknown_job_is_404():
    response = client.get("/api/research/jobs/abc123")
    assert response.status_code == 404
    assert "No analysis job" in response.json()["detail"]


def test_current_job_is_null_when_nothing_runs():
    response = client.get("/api/companies/TESTCO/research/job")
    assert response.status_code == 200
    assert response.json() is None


def test_running_job_is_found_and_not_started_twice():
    job, is_new = create_job("TESTCO")  # registered, not yet run
    assert is_new

    again = client.post("/api/companies/TESTCO/research/jobs").json()
    assert again["id"] == job.id
    assert client.get("/api/companies/TESTCO/research/job").json()["id"] == job.id
