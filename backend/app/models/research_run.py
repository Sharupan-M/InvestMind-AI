"""
The research_runs table: one row per completed research run.

The complete ResearchReport (metrics, Bull, Bear, Judge) is stored as JSON
in `report_json`. It is always read as a whole, so splitting it into many
tables would add code without benefit. The fields used for listing and
filtering (ticker, date, verdict, confidence) also get their own columns.

The stored report includes the metrics exactly as the agents saw them, so
an old report stays accurate even if the company data is corrected later.
"""

from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class ResearchRun(Base):
    __tablename__ = "research_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(6), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    verdict: Mapped[str] = mapped_column(String(30))
    confidence: Mapped[str] = mapped_column(String(10))
    data_status: Mapped[str] = mapped_column(String(10))
    model_used: Mapped[str | None] = mapped_column(String(100))
    report_json: Mapped[str] = mapped_column(Text)
