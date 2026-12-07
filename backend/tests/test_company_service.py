"""
Tests for loading and validating company data files.

Most tests write files into `tmp_path`, a temporary folder Pytest creates
for each test, so the real datasets are never touched.
"""

import json
from datetime import date

import pytest
from pydantic import ValidationError

from app.services.company_service import (
    CompanyDataError,
    CompanyNotFoundError,
    get_company,
    list_companies,
)
from tests.conftest import make_company, make_period

VALID = {
    "ticker": "TESTCO",
    "cse_symbol": "TESTCO.N0000",
    "name": "Test Company PLC",
    "sector": "Testing",
    "industry_type": "standard",
    "unit": "LKR millions",
    "data_status": "template",
    "periods": [],
}


def write(folder, name, data):
    path = folder / name
    path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return path


def test_get_company_is_case_insensitive(tmp_path):
    write(tmp_path, "TESTCO.json", VALID)
    assert get_company("testco", data_dir=tmp_path).name == "Test Company PLC"


def test_unknown_ticker(tmp_path):
    with pytest.raises(CompanyNotFoundError):
        get_company("NOPE", data_dir=tmp_path)


def test_path_tricks_are_rejected(tmp_path):
    with pytest.raises(CompanyNotFoundError):
        get_company("../secret", data_dir=tmp_path)


def test_broken_json_names_the_file(tmp_path):
    write(tmp_path, "TESTCO.json", '{"ticker": "TESTCO",')
    with pytest.raises(CompanyDataError, match="TESTCO.json"):
        get_company("TESTCO", data_dir=tmp_path)


def test_file_name_must_match_ticker(tmp_path):
    write(tmp_path, "OTHER.json", VALID)
    with pytest.raises(CompanyDataError, match="must match"):
        get_company("OTHER", data_dir=tmp_path)


def test_typo_in_figure_name_is_caught():
    with pytest.raises(ValidationError, match="revenu"):
        make_company([make_period("FY2024/25", date(2025, 3, 31), revenu=100)])


def test_bank_figures_not_allowed_for_standard_company():
    with pytest.raises(ValidationError, match="customer_deposits"):
        make_company([make_period("FY2024/25", date(2025, 3, 31), customer_deposits=100)])


def test_every_period_needs_a_source():
    period = make_period("FY2024/25", date(2025, 3, 31), revenue=100)
    del period["source"]
    with pytest.raises(ValidationError, match="source"):
        make_company([period])


def test_draft_status_needs_periods():
    with pytest.raises(ValidationError, match="no periods"):
        make_company([], data_status="draft")


def test_real_dataset_files_are_valid():
    """Guards your real data entry: fails if any company file is broken."""
    tickers = {c.ticker for c in list_companies()}
    assert {"DIAL", "CARG", "JKH", "HAYL", "COMB"} <= tickers


def test_interim_period_must_have_valid_months():
    with pytest.raises(ValidationError, match="3, 6 or 9"):
        make_company([make_period("4M", date(2025, 7, 31), period_type="interim",
                                  months=4, revenue=1)])


def test_annual_period_must_be_twelve_months():
    with pytest.raises(ValidationError, match="months = 12"):
        make_company([make_period("FY", date(2025, 3, 31), months=9, revenue=1)])
