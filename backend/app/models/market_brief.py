"""
The market_briefs table: one row per successful market search. The brief
is stored whole as JSON; the index history is built from all rows.
"""

from datetime import datetime

from sqlalchemy import DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.research_run import utc_now


class MarketBriefRow(Base):
    __tablename__ = "market_briefs"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now,
                                                 index=True)
    brief_json: Mapped[str] = mapped_column(Text)
