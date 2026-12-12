"""API shapes for saved research runs."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.agents import Confidence, Verdict
from app.schemas.company import DataStatus
from app.schemas.research import ResearchReport


class ResearchRunSummary(BaseModel):
    """One line in a company's research history."""
    id: int
    ticker: str
    created_at: datetime
    verdict: Verdict
    confidence: Confidence
    data_status: DataStatus
    model_used: str | None


class SavedResearch(BaseModel):
    """A complete saved report."""
    id: int
    created_at: datetime
    report: ResearchReport
