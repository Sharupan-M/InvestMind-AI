"""
Tests for the Judge and the full research workflow. A FakeLLM returns
prepared answers in order, so no real Gemini call is made.

standard_company (conftest.py) is verified, has two annual periods with
audit status unknown, so the confidence limit is "medium".
"""

import pytest

from app.agents.judge import build_judge_prompt, run_judge
from app.schemas.agents import (
    AnalystCase,
    AnalystReport,
    CasePoint,
    CitedPoint,
    JudgeDecision,
    JudgeFindingDraft,
)
from app.services.financial_service import calculate_metrics
from app.schemas.news import WebSearchResult
from app.workflows import research


class FakeLLM:
    """Returns the prepared answers one by one, in call order."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.calls = []
        self.last_model_used = "fake-model"

    def generate_structured(self, *, system_instruction, prompt, response_model):
        self.calls.append({"system": system_instruction, "prompt": prompt,
                           "response_model": response_model})
        return self.answers.pop(0)

    def search_web(self, *, system_instruction, prompt):
        self.calls.append({"system": system_instruction, "prompt": prompt})
        return WebSearchResult(text="NONE")


@pytest.fixture
def analysis(standard_company):
    return calculate_metrics(standard_company)


def analyst_report(analysis, role, points):
    """points: list of (claim, [metric ids]) that are all valid."""
    return AnalystReport(
        role=role, ticker=analysis.ticker, summary=f"{role} summary",
        caveats=[f"{role} caveat"], rejected_points=[],
        points=[CitedPoint(claim=c, evidence=[analysis.get_metric(i) for i in ids])
                for c, ids in points],
    )


@pytest.fixture
def bull(analysis):
    return analyst_report(analysis, "bull", [("Revenue grew.", ["revenue_growth@FY2024/25"])])


@pytest.fixture
def bear(analysis):
    return analyst_report(analysis, "bear", [("Liquidity fell.", ["current_ratio@FY2024/25"])])


def decision(**overrides):
    data = dict(
        verdict="bull_case_stronger", confidence="medium",
        confidence_explanation="Two verified years.",
        takeaways=["Growth is broad-based.", "Liquidity weakened."],
        summary="Growth outweighs the liquidity decline.",
        bull_assessment="Well supported.", bear_assessment="Partly supported.",
        key_findings=[JudgeFindingDraft(headline="Test finding", finding="Revenue grew strongly.",
                                        evidence_ids=["revenue_growth@FY2024/25"],
                                        favours="bull")],
        open_questions=["Audited results for a third year."],
        outlook="hold",
        outlook_reasoning="Hold until audited results confirm the growth; buy only if they do.",
        before_investing=["Read the audited annual report."],
    )
    data.update(overrides)
    return JudgeDecision(**data)


def test_judge_report_keeps_verdict_and_cited_findings(analysis, bull, bear):
    llm = FakeLLM(decision())
    report = run_judge(analysis, bull, bear, llm)

    assert report.verdict == "bull_case_stronger"
    assert report.confidence == "medium"
    assert report.confidence_adjustments == []
    assert report.key_findings[0].evidence[0].value == 20.0
    assert report.warnings == []
    assert report.model_used == "fake-model"
    assert llm.calls[0]["response_model"] is JudgeDecision


def test_confidence_above_the_limit_is_lowered(analysis, bull, bear):
    report = run_judge(analysis, bull, bear, FakeLLM(decision(confidence="high")))
    assert report.confidence == "medium"
    assert "lowered from high to medium" in report.confidence_adjustments[0]


def test_finding_with_invented_metric_is_rejected(analysis, bull, bear):
    bad = JudgeFindingDraft(headline="Test finding", finding="Margins are superb.",
                            evidence_ids=["gross_margin@FY2024/25"], favours="bull")
    report = run_judge(analysis, bull, bear, FakeLLM(decision(key_findings=[bad])))
    assert report.key_findings == []
    assert "not a known metric" in report.rejected_findings[0].reasons[0]


def test_recommendation_language_is_flagged(analysis, bull, bear):
    llm = FakeLLM(decision(summary="Investors should buy the shares."))
    report = run_judge(analysis, bull, bear, llm)
    assert any("recommendation language" in w for w in report.warnings)


def test_insufficient_evidence_is_a_valid_verdict(analysis, bull, bear):
    llm = FakeLLM(decision(verdict="insufficient_evidence", confidence="low",
                           key_findings=[]))
    report = run_judge(analysis, bull, bear, llm)
    assert report.verdict == "insufficient_evidence"


def test_no_supported_points_skips_gemini(analysis):
    empty_bull = analyst_report(analysis, "bull", [])
    empty_bear = analyst_report(analysis, "bear", [])
    llm = FakeLLM()
    report = run_judge(analysis, empty_bull, empty_bear, llm)

    assert llm.calls == []
    assert report.verdict == "insufficient_evidence"
    assert report.confidence == "low"
    assert report.model_used is None


def test_prompt_contains_both_cases_and_the_limit(analysis, bull, bear):
    prompt = build_judge_prompt(analysis, bull, bear)
    assert "BULL CASE:" in prompt and "BEAR CASE:" in prompt
    assert "Revenue grew. [evidence: revenue_growth@FY2024/25]" in prompt
    assert "Liquidity fell. [evidence: current_ratio@FY2024/25]" in prompt
    assert "CONFIDENCE LIMIT: at most medium." in prompt
    assert "roe@FY2024/25 | Return on equity" in prompt  # the same data table


def test_judge_rules_keep_buy_sell_to_the_outlook(analysis, bull, bear):
    llm = FakeLLM(decision())
    run_judge(analysis, bull, bear, llm)
    rules = llm.calls[0]["system"]
    assert "free of buy,\n   sell or hold language" in rules
    assert "Never give a price target" in rules


def test_full_workflow_runs_bull_bear_then_judge(monkeypatch, standard_company):
    monkeypatch.setattr(research, "get_company", lambda ticker: standard_company)
    bull_case = AnalystCase(summary="Up.", caveats=[], points=[
        CasePoint(headline="Test point", claim="Revenue grew.", evidence_ids=["revenue_growth@FY2024/25"])])
    bear_case = AnalystCase(summary="Down.", caveats=[], points=[
        CasePoint(headline="Test point", claim="Liquidity fell.", evidence_ids=["current_ratio@FY2024/25"])])
    llm = FakeLLM(bull_case, bear_case, decision())

    result = research.run_research("TESTCO", llm)

    roles = [call["system"] for call in llm.calls]
    assert "News Researcher" in roles[0]
    assert "Bull Analyst" in roles[1]
    assert "Bear Analyst" in roles[2]
    assert "You are the Judge" in roles[3]
    assert result.news.status == "none"
    assert result.bull.points[0].claim == "Revenue grew."
    assert result.bear.points[0].claim == "Liquidity fell."
    assert result.judge.verdict == "bull_case_stronger"
    assert result.analysis.ticker == "TESTCO"


def test_takeaways_and_finding_headlines_are_kept(analysis, bull, bear):
    report = run_judge(analysis, bull, bear, FakeLLM(decision()))
    assert report.takeaways == ["Growth is broad-based.", "Liquidity weakened."]
    assert report.key_findings[0].headline == "Test finding"


def test_invented_number_in_takeaway_is_flagged(analysis, bull, bear):
    llm = FakeLLM(decision(takeaways=["Revenue jumped 77% this year."]))
    report = run_judge(analysis, bull, bear, llm)
    assert any("takeaway 1" in w and "'77'" in w for w in report.warnings)


def test_invented_number_in_finding_headline_is_rejected(analysis, bull, bear):
    bad = JudgeFindingDraft(headline="Revenue up 77%", finding="Revenue grew strongly.",
                            evidence_ids=["revenue_growth@FY2024/25"], favours="bull")
    report = run_judge(analysis, bull, bear, FakeLLM(decision(key_findings=[bad])))
    assert report.key_findings == []
    assert report.rejected_findings[0].headline == "Revenue up 77%"


def test_outlook_is_kept_and_its_buy_sell_language_is_not_flagged(analysis, bull, bear):
    report = run_judge(analysis, bull, bear, FakeLLM(decision()))
    assert report.outlook == "hold"
    assert report.before_investing == ["Read the audited annual report."]
    assert report.warnings == []  # "buy" in the outlook reasoning is expected


def test_buy_language_outside_the_outlook_is_still_flagged(analysis, bull, bear):
    report = run_judge(analysis, bull, bear, FakeLLM(decision(summary="Investors should buy now.")))
    assert any("recommendation language" in w for w in report.warnings)


def test_no_outlook_without_enough_evidence(analysis, bear):
    empty_bull = analyst_report(analysis, "bull", [])
    empty_bear = analyst_report(analysis, "bear", [])
    report = run_judge(analysis, empty_bull, empty_bear, FakeLLM())
    assert report.verdict == "insufficient_evidence"
    assert report.outlook is None


def test_invented_number_in_outlook_is_flagged(analysis, bull, bear):
    report = run_judge(analysis, bull, bear, FakeLLM(decision(
        outlook_reasoning="Fair value is LKR 95 a share.")))
    assert any("outlook reasoning" in w and "95" in w for w in report.warnings)
