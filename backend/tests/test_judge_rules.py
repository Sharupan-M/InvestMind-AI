"""Tests for the rules Python enforces on the Judge."""

from datetime import date

import pytest

from app.agents.judge_rules import (
    apply_confidence_cap,
    confidence_cap,
    insufficient_evidence_reason,
    recommendation_phrases,
)
from app.schemas.agents import AnalystReport, CitedPoint
from app.services.financial_service import calculate_metrics
from tests.conftest import make_company, make_period

FIGURES = dict(revenue=1000, net_profit=100, total_assets=2000, total_liabilities=1500,
               total_equity=500, current_assets=600, current_liabilities=300,
               total_borrowings=250, eps=2.0)


def report(role, n_points):
    return AnalystReport(role=role, ticker="TESTCO", summary="s", caveats=[],
                         rejected_points=[],
                         points=[CitedPoint(claim="c", evidence=[])] * n_points)


# ---- confidence cap -----------------------------------------------------

def test_verified_audited_annual_data_allows_high():
    company = make_company([
        make_period("FY2023/24", date(2024, 3, 31), audited=True, **FIGURES),
        make_period("FY2024/25", date(2025, 3, 31), audited=True, **FIGURES),
    ])
    cap, reasons = confidence_cap(calculate_metrics(company))
    assert cap == "high"
    assert reasons == []


def test_draft_data_caps_at_medium():
    company = make_company([
        make_period("FY2023/24", date(2024, 3, 31), audited=True, **FIGURES),
        make_period("FY2024/25", date(2025, 3, 31), audited=True, **FIGURES),
    ], data_status="draft")
    cap, reasons = confidence_cap(calculate_metrics(company))
    assert cap == "medium"
    assert "not been verified" in reasons[0]


def test_interim_unaudited_data_caps_at_medium():
    company = make_company([
        make_period("9M Sep 2024", date(2024, 9, 30), period_type="interim", months=9,
                    audited=False, **FIGURES),
        make_period("9M Sep 2025", date(2025, 9, 30), period_type="interim", months=9,
                    audited=False, **FIGURES),
    ])
    cap, reasons = confidence_cap(calculate_metrics(company))
    assert cap == "medium"
    assert any("interim" in r for r in reasons)
    assert any("audited" in r for r in reasons)


def test_single_period_caps_at_low():
    company = make_company([make_period("FY2024/25", date(2025, 3, 31),
                                        audited=True, **FIGURES)])
    cap, reasons = confidence_cap(calculate_metrics(company))
    assert cap == "low"
    assert any("year-on-year" in r for r in reasons)


def test_apply_cap_lowers_and_explains():
    company = make_company([make_period("FY2024/25", date(2025, 3, 31), **FIGURES)])
    confidence, notes = apply_confidence_cap("high", calculate_metrics(company))
    assert confidence == "low"
    assert notes[0].startswith("Confidence lowered from high to low")


def test_apply_cap_keeps_confidence_below_cap():
    company = make_company([make_period("FY2024/25", date(2025, 3, 31), **FIGURES)])
    assert apply_confidence_cap("low", calculate_metrics(company)) == ("low", [])


# ---- recommendation language -------------------------------------------

@pytest.mark.parametrize("text", [
    "Investors should buy the shares.",
    "We would SELL at this level.",
    "The stock looks undervalued.",
    "A price target of 20 is reasonable.",
    "We recommend caution.",
    "Maintain a hold rating.",
])
def test_recommendation_language_is_detected(text):
    assert recommendation_phrases(text) != []


@pytest.mark.parametrize("text", [
    "Shareholders' equity grew.",
    "Margins hold steady across periods.",
    "The holding company reported higher revenue.",
])
def test_ordinary_language_is_not_flagged(text):
    assert recommendation_phrases(text) == []


# ---- insufficient evidence ----------------------------------------------

def test_no_values_means_insufficient():
    analysis = calculate_metrics(make_company([], data_status="template"))
    assert "No financial metric" in insufficient_evidence_reason(
        analysis, report("bull", 0), report("bear", 0))


def test_no_accepted_points_means_insufficient(standard_company):
    analysis = calculate_metrics(standard_company)
    assert "Neither analyst" in insufficient_evidence_reason(
        analysis, report("bull", 0), report("bear", 0))


def test_one_side_with_points_can_be_judged(standard_company):
    analysis = calculate_metrics(standard_company)
    assert insufficient_evidence_reason(analysis, report("bull", 2), report("bear", 0)) is None
