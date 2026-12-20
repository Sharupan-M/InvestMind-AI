"""
Schemas for the market-wide view: today's index levels and the latest
Colombo Stock Exchange news, found by the Market Researcher with Google
Search. Like company news, an item is kept only if Google returned a
source page for it.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.news import WebSource

IndexName = Literal["ASPI", "S&P SL20"]
# Decides the illustration shown with a news item on the website.
NewsTopic = Literal["market", "banking", "telecom", "earnings", "economy",
                    "policy", "company", "other"]


class IndexReading(BaseModel):
    index: IndexName
    date: str                     # "2026-12-17", the trading day
    value: float                  # the closing (or latest) level
    change: float | None = None   # points versus the previous close
    change_percent: float | None = None
    sources: list[WebSource]


class MarketNewsItem(BaseModel):
    id: str                       # "market:1"
    date: str | None = None
    topic: NewsTopic = "other"
    text: str
    sources: list[WebSource]


class MarketBrief(BaseModel):
    searched_at: datetime
    model_used: str | None = None
    indices: list[IndexReading] = []
    news: list[MarketNewsItem] = []
    queries: list[str] = []


class IndexPoint(BaseModel):
    date: str
    value: float


class MarketState(BaseModel):
    """What the website gets: the latest brief, the index history built up
    from every brief so far, and whether a new search is running."""
    brief: MarketBrief | None = None
    history: dict[str, list[IndexPoint]] = {}
    refreshing: bool = False
    last_error: str | None = None
