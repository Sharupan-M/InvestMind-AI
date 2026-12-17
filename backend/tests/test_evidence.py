"""
Tests for the citation checker. Uses the made-up `standard_company`
fixture from conftest.py, where for FY2024/25:
    ROE = 150 / 600 x 100 = 25.0 %
    net profit margin = 150 / 1200 x 100 = 12.5 %
    revenue growth = (1200 - 1000) / 1000 x 100 = 20.0 %
    revenue = 1200 (LKR millions)
"""

import pytest

from app.agents.evidence import check_case, unsupported_numbers
from app.schemas.agents import AnalystCase, CasePoint
from app.services.financial_service import calculate_metrics


@pytest.fixture
def analysis(standard_company):
    return calculate_metrics(standard_company)


def check_one(analysis, claim, evidence_ids):
    case = AnalystCase(summary="s", caveats=[],
                       points=[CasePoint(headline="Test point", claim=claim, evidence_ids=evidence_ids)])
    return check_case(case, analysis)


def test_valid_citation_is_accepted_with_real_values(analysis):
    accepted, rejected = check_one(analysis, "Returns on equity improved strongly.",
                                   ["roe@FY2024/25"])
    assert rejected == []
    assert accepted[0].evidence[0].value == 25.0


def test_unknown_metric_is_rejected(analysis):
    accepted, rejected = check_one(analysis, "Margins are huge.", ["gross_margin@FY2024/25"])
    assert accepted == []
    assert "not a known metric" in rejected[0].reasons[0]


def test_metric_without_value_is_rejected(analysis):
    # The first year has no earlier year to compare with.
    accepted, rejected = check_one(analysis, "Revenue grew.", ["revenue_growth@FY2023/24"])
    assert accepted == []
    assert "has no value (missing_data)" in rejected[0].reasons[0]


def test_point_without_evidence_is_rejected(analysis):
    accepted, rejected = check_one(analysis, "The company is well run.", [])
    assert accepted == []
    assert rejected[0].reasons == ["No evidence cited."]


def test_one_bad_id_rejects_the_whole_point(analysis):
    accepted, rejected = check_one(analysis, "Profitable and growing.",
                                   ["roe@FY2024/25", "roe@FY2030"])
    assert accepted == []
    assert len(rejected) == 1


def test_duplicate_ids_are_counted_once(analysis):
    accepted, _ = check_one(analysis, "ROE rose.", ["roe@FY2024/25", "roe@FY2024/25"])
    assert len(accepted[0].evidence) == 1


def test_matching_number_in_claim_is_accepted(analysis):
    accepted, rejected = check_one(analysis, "ROE reached 25% in FY2024/25.",
                                   ["roe@FY2024/25"])
    assert rejected == []


def test_invented_number_in_claim_is_rejected(analysis):
    accepted, rejected = check_one(analysis, "ROE reached 40%.", ["roe@FY2024/25"])
    assert accepted == []
    assert "'40'" in rejected[0].reasons[0]


def test_number_must_match_a_cited_metric_not_just_any_metric(analysis):
    # 12.5 is the net margin, but only ROE is cited.
    accepted, rejected = check_one(analysis, "ROE of 12.5%.", ["roe@FY2024/25"])
    assert accepted == []


@pytest.mark.parametrize("text", [
    "Revenue grew by 20%.",          # exact
    "Revenue grew by 20.0 percent.", # extra decimal
    "Revenue reached 1,200 million.",
    "Revenue reached 1.2 billion.",  # 1200 millions scaled
    "Results for 12 months to FY2024/25.",  # small count + period label
])
def test_allowed_ways_of_writing_numbers(analysis, text):
    metrics = [analysis.get_metric("revenue_growth@FY2024/25"),
               analysis.get_metric("revenue@FY2024/25")]
    labels = [p.label for p in analysis.periods]
    assert unsupported_numbers(text, metrics, labels) == []


def test_rounding_is_limited(analysis):
    metrics = [analysis.get_metric("roe@FY2024/25")]  # 25.0
    assert unsupported_numbers("ROE of 25.2%", metrics, []) == []  # within 1%
    assert unsupported_numbers("ROE of 25.4%", metrics, []) == ["25.4"]  # too far


def test_headline_is_kept_with_the_accepted_point(analysis):
    case = AnalystCase(summary="s", caveats=[], points=[
        CasePoint(headline="Returns on equity improved", claim="Detail.",
                  evidence_ids=["roe@FY2024/25"])])
    accepted, _ = check_case(case, analysis)
    assert accepted[0].headline == "Returns on equity improved"


def test_invented_number_in_headline_is_rejected(analysis):
    # The detail is clean, but the short headline slips in a made-up figure.
    case = AnalystCase(summary="s", caveats=[], points=[
        CasePoint(headline="Revenue jumped 77%", claim="Revenue grew strongly.",
                  evidence_ids=["revenue_growth@FY2024/25"])])
    accepted, rejected = check_case(case, analysis)
    assert accepted == []
    assert rejected[0].headline == "Revenue jumped 77%"
    assert "'77'" in rejected[0].reasons[0]
