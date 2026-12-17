"""
Tests for the Bull and Bear analysts. A FakeLLM stands in for Gemini: it
returns a prepared AnalystCase and remembers what it was sent, so no real
API call is made.
"""

import pytest

from app.agents.analysts import build_prompt, run_bear_analyst, run_bull_analyst
from app.schemas.agents import AnalystCase, CasePoint
from app.services.financial_service import calculate_metrics
from tests.conftest import make_company, make_period


class FakeLLM:
    def __init__(self, case: AnalystCase):
        self.case = case
        self.calls = []
        self.last_model_used = "fake-model"

    def generate_structured(self, *, system_instruction, prompt, response_model):
        self.calls.append({"system": system_instruction, "prompt": prompt,
                           "response_model": response_model})
        return self.case


@pytest.fixture
def analysis(standard_company):
    return calculate_metrics(standard_company)


def make_case(*points, summary="Summary.", caveats=()):
    return AnalystCase(summary=summary, caveats=list(caveats),
                       points=[CasePoint(headline="Test point", claim=c, evidence_ids=ids) for c, ids in points])


def test_bull_report_keeps_valid_and_rejects_invented_points(analysis):
    llm = FakeLLM(make_case(
        ("Revenue grew solidly.", ["revenue_growth@FY2024/25"]),
        ("Gross margin is excellent.", ["gross_margin@FY2024/25"]),  # invented
    ))
    report = run_bull_analyst(analysis, llm)

    assert report.role == "bull"
    assert report.ticker == "TESTCO"
    assert [p.claim for p in report.points] == ["Revenue grew solidly."]
    assert report.points[0].evidence[0].value == 20.0
    assert report.rejected_points[0].claim == "Gross margin is excellent."
    assert report.model_used == "fake-model"


def test_bull_and_bear_get_different_roles_but_same_data(analysis):
    bull_llm, bear_llm = FakeLLM(make_case()), FakeLLM(make_case())
    run_bull_analyst(analysis, bull_llm)
    run_bear_analyst(analysis, bear_llm)

    bull, bear = bull_llm.calls[0], bear_llm.calls[0]
    assert "You are the Bull Analyst" in bull["system"]
    assert "You are the Bear Analyst" in bear["system"]
    assert bull["prompt"] == bear["prompt"]
    assert bull["response_model"] is AnalystCase


def test_rules_forbid_recommendations(analysis):
    llm = FakeLLM(make_case())
    run_bear_analyst(analysis, llm)
    assert "Never give a buy, sell or hold recommendation" in llm.calls[0]["system"]


def test_prompt_lists_metric_ids_values_and_gaps(analysis):
    prompt = build_prompt(analysis)
    assert "roe@FY2024/25 | Return on equity | 25.00%" in prompt
    assert "revenue@FY2024/25 | Revenue | 1,200" in prompt
    assert "revenue_growth@FY2023/24 | Revenue growth | no value (missing_data), do not cite" in prompt
    assert "Amounts are in LKR millions." in prompt
    assert "KNOWN GAPS AND LIMITATIONS:" in prompt


def test_invented_number_in_summary_gives_a_warning(analysis):
    llm = FakeLLM(make_case(summary="ROE of 77% shows strength."))
    report = run_bull_analyst(analysis, llm)
    assert len(report.warnings) == 1
    assert "'77'" in report.warnings[0]


def test_real_number_in_summary_gives_no_warning(analysis):
    llm = FakeLLM(make_case(summary="ROE reached 25% in FY2024/25."))
    assert run_bull_analyst(analysis, llm).warnings == []


def test_no_data_returns_report_without_calling_gemini():
    analysis = calculate_metrics(make_company([], data_status="template"))
    llm = FakeLLM(make_case())
    report = run_bull_analyst(analysis, llm)

    assert llm.calls == []
    assert report.points == []
    assert "Not enough data" in report.summary
    assert report.model_used is None


def test_interim_note_reaches_the_prompt():
    from datetime import date
    company = make_company([
        make_period("9M Sep 2025", date(2025, 9, 30), period_type="interim", months=9,
                    revenue=900, net_profit=90, total_assets=2000, total_liabilities=1500,
                    total_equity=500, current_assets=600, current_liabilities=300,
                    total_borrowings=250, eps=1.5),
    ])
    prompt = build_prompt(calculate_metrics(company))
    assert "9 months ended 2025-09-30, interim" in prompt
    assert "not annualised" in prompt
