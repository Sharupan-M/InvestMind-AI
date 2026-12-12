"""
Rules for the Judge that Python enforces, whatever Gemini says.

1. Confidence cap: the quality of the data limits how confident the Judge
   may be. Unverified, interim or unaudited data can never give "high"
   confidence; data without any year-on-year comparison gives at most
   "low". If Gemini goes above the cap, Python lowers the level and
   records why.

2. Recommendation check: the Judge must not tell anyone to buy, sell or
   hold. Text that sounds like an investment recommendation is flagged.

3. Insufficient evidence: when there is nothing to judge (no metric with a
   value, or neither analyst has a single accepted point), Python decides
   "insufficient_evidence" itself, without asking Gemini.
"""

import re

from app.schemas.agents import AnalystReport, Confidence
from app.schemas.financial import FinancialAnalysis

CONFIDENCE_ORDER: list[Confidence] = ["low", "medium", "high"]

RECOMMENDATION_PATTERN = re.compile(
    r"\b(buy|sell|accumulate|undervalued|overvalued|"
    r"price target|target price|recommend\w*|hold (rating|recommendation)|"
    r"(investors|you) should)\b",
    re.IGNORECASE,
)


def confidence_cap(analysis: FinancialAnalysis) -> tuple[Confidence, list[str]]:
    """The highest confidence the data allows, and the reasons for the cap."""
    cap: Confidence = "high"
    reasons: list[str] = []

    def lower_to(level: Confidence, reason: str) -> None:
        nonlocal cap
        reasons.append(reason)
        if CONFIDENCE_ORDER.index(level) < CONFIDENCE_ORDER.index(cap):
            cap = level

    if analysis.data_status != "verified":
        lower_to("medium", "The data has not been verified against the source documents.")
    if analysis.periods and all(p.period_type == "interim" for p in analysis.periods):
        lower_to("medium", "All periods are interim results, not full years.")
    if analysis.periods and not any(p.source.audited for p in analysis.periods):
        lower_to("medium", "None of the periods is audited.")

    has_growth = any(m.key.endswith("_growth") and m.value is not None
                     for m in analysis.metrics)
    if not has_growth:
        lower_to("low", "No year-on-year comparison is possible with this data.")

    return cap, reasons


def apply_confidence_cap(confidence: Confidence, analysis: FinancialAnalysis
                         ) -> tuple[Confidence, list[str]]:
    """Lower `confidence` to the cap if needed. Returns (confidence, notes)."""
    cap, reasons = confidence_cap(analysis)
    if CONFIDENCE_ORDER.index(confidence) <= CONFIDENCE_ORDER.index(cap):
        return confidence, []
    note = f"Confidence lowered from {confidence} to {cap}: " + " ".join(reasons)
    return cap, [note]


def recommendation_phrases(text: str) -> list[str]:
    """Phrases in `text` that sound like an investment recommendation."""
    return [match.group(0) for match in RECOMMENDATION_PATTERN.finditer(text)]


def insufficient_evidence_reason(analysis: FinancialAnalysis, bull: AnalystReport,
                                 bear: AnalystReport) -> str | None:
    """Why there is nothing to judge, or None when the Judge can proceed."""
    if not any(m.value is not None for m in analysis.metrics):
        return "No financial metric has a value, so there is nothing to assess."
    if not bull.points and not bear.points:
        return ("Neither analyst made a point that passed the citation check, "
                "so there is no supported argument to weigh.")
    return None
