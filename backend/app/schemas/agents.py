"""
Pydantic schemas for the Bull and Bear Analyst agents.

There are two kinds of schema here:

1. What Gemini must return (`AnalystCase`). Every point has a claim and
   the metric ids it is based on, e.g. ["roe@9M Sep 2026"]. The Field
   descriptions are sent to Gemini as part of the response schema.

2. What the app keeps after Python has checked the citations
   (`AnalystReport`). Accepted points carry the full MetricResult for
   each cited id, so the frontend shows the real, Python-calculated
   values next to the claim. Points that failed the check are kept
   separately with the reasons, so nothing is silently dropped.
"""

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.financial import MetricResult
from app.schemas.news import NewsItem

AnalystRole = Literal["bull", "bear"]


# ---- 1. Gemini's answer -------------------------------------------------

class CasePoint(BaseModel):
    headline: str = Field(
        description="The point as one short bullet a busy reader can scan, "
        "at most 12 words, e.g. 'Net profit roughly doubled on the same period "
        "last year'. Words only, no figures."
    )
    claim: str = Field(
        description="The detail behind the headline, shown when the reader asks "
        "for more: two or three sentences making a single argument. Describe "
        "direction and size in words; do not restate figures."
    )
    evidence_ids: list[str] = Field(
        description="Ids of the metrics that support the claim, copied exactly "
        "from the METRICS list, e.g. 'roe@9M Sep 2026'. May also include news "
        "ids from the NEWS list, e.g. 'news:2'."
    )


class AnalystCase(BaseModel):
    summary: str = Field(
        description="One sentence, at most 25 words, summarising the case."
    )
    points: list[CasePoint] = Field(
        description="The arguments, strongest first. At most five."
    )
    caveats: list[str] = Field(
        description="Limitations of the data that weaken this case, such as "
        "unaudited, interim or missing figures."
    )


# ---- 2. After Python's checks -------------------------------------------

class CitedPoint(BaseModel):
    # Runs saved before headlines existed have none; the frontend then
    # uses the first sentence of the claim.
    headline: str = ""
    claim: str
    evidence: list[MetricResult]  # the real values behind the claim
    news: list[NewsItem] = []      # cited news items, with their sources


class RejectedPoint(BaseModel):
    headline: str = ""
    claim: str
    evidence_ids: list[str]
    reasons: list[str]  # why the citation check failed


class AnalystReport(BaseModel):
    role: AnalystRole
    ticker: str
    summary: str
    points: list[CitedPoint]
    rejected_points: list[RejectedPoint]
    caveats: list[str]
    # Problems found outside the points, e.g. a figure in the summary that
    # does not match any calculated metric.
    warnings: list[str] = []
    model_used: str | None = None  # None when no AI call was needed


# ---- 3. The Judge --------------------------------------------------------
# The Judge weighs the two cases. Its verdict says which case the DATA
# supports better. It is never a buy/sell/hold recommendation.

Verdict = Literal[
    "bull_case_stronger",     # the data mostly supports the Bull case
    "bear_case_stronger",     # the data mostly supports the Bear case
    "balanced",               # both cases are about equally supported
    "insufficient_evidence",  # the data is too thin to judge
]
Confidence = Literal["low", "medium", "high"]
Favours = Literal["bull", "bear", "neither"]
# The Judge's outlook: an AI prediction, always shown with a disclaimer.
Outlook = Literal["buy", "hold", "sell"]


class JudgeFindingDraft(BaseModel):
    headline: str = Field(
        description="The finding as one short bullet, at most 12 words. Words "
        "only, no figures."
    )
    finding: str = Field(
        description="The detail behind the headline: one or two sentences on a "
        "deciding fact. Describe direction and size in words; do not restate figures."
    )
    evidence_ids: list[str] = Field(
        description="Ids of the metrics behind the finding, copied exactly from "
        "the METRICS list. May also include news ids, e.g. 'news:2'."
    )
    favours: Favours = Field(description="Which case this finding supports.")


class JudgeDecision(BaseModel):
    """What Gemini must return for the Judge."""
    verdict: Verdict
    confidence: Confidence
    confidence_explanation: str = Field(
        description="Why this confidence level: data quality, number and type "
        "of periods, and how clear the evidence is."
    )
    takeaways: list[str] = Field(
        description="Three to five bullets, each at most 15 words, giving a busy "
        "reader the reasoning behind the verdict. Words only, no figures."
    )
    summary: str = Field(
        description="Two or three sentences explaining the verdict, shown when "
        "the reader asks for detail."
    )
    bull_assessment: str = Field(
        description="One or two sentences: how well the Bull case holds up, and why."
    )
    bear_assessment: str = Field(
        description="One or two sentences: how well the Bear case holds up, and why."
    )
    key_findings: list[JudgeFindingDraft] = Field(
        description="The facts that decided the verdict, most important first. At most five."
    )
    open_questions: list[str] = Field(
        description="Information not in the data that would most change the "
        "assessment, e.g. audited full-year results."
    )
    outlook: Outlook = Field(
        description="Your outlook on the share, as a prediction only: buy, hold "
        "or sell, based on the figures, the news and the valuation data."
    )
    outlook_reasoning: str = Field(
        description="Two or three sentences explaining the outlook, naming the "
        "deciding figures, news or valuation facts in words and the main risk "
        "that would change it."
    )
    before_investing: list[str] = Field(
        description="Two to four short checks a reader should make before acting "
        "on the outlook, e.g. 'Read the audited annual report due in June'."
    )


class JudgeFinding(BaseModel):
    headline: str = ""
    finding: str
    favours: Favours
    evidence: list[MetricResult]
    news: list[NewsItem] = []


class JudgeReport(BaseModel):
    ticker: str
    verdict: Verdict
    confidence: Confidence
    confidence_explanation: str
    # Changes Python made to the Judge's confidence, with the reasons.
    confidence_adjustments: list[str] = []
    # Short bullets; empty for runs saved before they existed.
    takeaways: list[str] = []
    summary: str
    bull_assessment: str
    bear_assessment: str
    key_findings: list[JudgeFinding]
    rejected_findings: list[RejectedPoint] = []
    open_questions: list[str] = []
    # The AI outlook; None for runs saved before it existed, and when there
    # was not enough evidence to judge.
    outlook: Outlook | None = None
    outlook_reasoning: str = ""
    before_investing: list[str] = []
    warnings: list[str] = []
    model_used: str | None = None
