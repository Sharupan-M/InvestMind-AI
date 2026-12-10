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

AnalystRole = Literal["bull", "bear"]


# ---- 1. Gemini's answer -------------------------------------------------

class CasePoint(BaseModel):
    claim: str = Field(
        description="One or two sentences making a single argument. Describe "
        "direction and size in words; do not restate figures."
    )
    evidence_ids: list[str] = Field(
        description="Ids of the metrics that support the claim, copied exactly "
        "from the METRICS list, e.g. 'roe@9M Sep 2026'."
    )


class AnalystCase(BaseModel):
    summary: str = Field(description="Two or three sentences summarising the case.")
    points: list[CasePoint] = Field(
        description="The arguments, strongest first. At most five."
    )
    caveats: list[str] = Field(
        description="Limitations of the data that weaken this case, such as "
        "unaudited, interim or missing figures."
    )


# ---- 2. After Python's checks -------------------------------------------

class CitedPoint(BaseModel):
    claim: str
    evidence: list[MetricResult]  # the real values behind the claim


class RejectedPoint(BaseModel):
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
