"""
Tests for the company endpoints. Each test gets its own temporary data
folder (pytest's `tmp_path`) holding the made-up test companies, so the
tests never depend on the real dataset files.
"""

import pytest
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch, standard_company):
    (tmp_path / "TESTCO.json").write_text(standard_company.model_dump_json())
    empty = standard_company.model_copy(update={"ticker": "EMPTY", "name": "Empty Co PLC",
                                               "periods": [],
                                               "data_status": "template"})
    (tmp_path / "EMPTY.json").write_text(empty.model_dump_json())
    monkeypatch.setattr(settings, "companies_dir", tmp_path)
    return tmp_path


def test_list_companies_returns_summaries_sorted_by_ticker():
    response = client.get("/api/companies")

    assert response.status_code == 200
    companies = response.json()
    assert [c["ticker"] for c in companies] == ["EMPTY", "TESTCO"]
    assert companies[1] == {
        "ticker": "TESTCO", "cse_symbol": "TESTCO.N0000", "name": "Test Company PLC",
        "sector": "Testing", "industry_type": "standard", "data_status": "verified",
        "period_count": 2, "latest_period": "FY2024/25",
    }
    assert companies[0]["latest_period"] is None  # no periods yet


def test_get_company_includes_periods_and_sources():
    response = client.get("/api/companies/testco")  # lower case works too

    assert response.status_code == 200
    body = response.json()
    assert body["ticker"] == "TESTCO"
    assert body["periods"][1]["figures"]["revenue"] == 1200
    assert body["periods"][1]["source"]["document"] == "Test fixture (not real data)"


def test_get_metrics_returns_python_calculations():
    response = client.get("/api/companies/TESTCO/metrics")

    assert response.status_code == 200
    metrics = {m["id"]: m for m in response.json()["metrics"]}
    assert metrics["roe@FY2024/25"]["value"] == 25.0
    assert metrics["revenue_growth@FY2023/24"]["status"] == "missing_data"


@pytest.mark.parametrize("path", ["/api/companies/NOPE", "/api/companies/NOPE/metrics",
                                  "/api/companies/a1"])
def test_unknown_or_invalid_ticker_returns_404(path):
    response = client.get(path)
    assert response.status_code == 404
    assert "detail" in response.json()


def test_broken_data_file_returns_500_without_details(data_dir):
    (data_dir / "BROKEN.json").write_text("{ not json")
    response = client.get("/api/companies/BROKEN")

    assert response.status_code == 500
    assert "invalid" in response.json()["detail"]
    assert "line" not in response.json()["detail"]  # details stay in the log


def test_cors_allows_the_frontend():
    response = client.get("/api/companies",
                          headers={"Origin": settings.frontend_origin})
    assert response.headers["access-control-allow-origin"] == settings.frontend_origin
