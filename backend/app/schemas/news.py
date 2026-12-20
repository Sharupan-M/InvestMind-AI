"""
Schemas for recent news, found by the News Researcher with Google Search.

Two levels:

1. What a grounded Gemini call returns (`WebSearchResult`): the answer text,
   the web pages Google Search actually returned (`WebSource`), and which
   part of the text each page supports (`SearchSupport`).

2. What the app keeps (`NewsItem`, `NewsDigest`). Python builds every news
   item from the answer text and keeps it ONLY if Google returned at least
   one source page for it, so every item links to where it came from.

News is reported by the media, not audited. The agents may cite it as
context (id "news:1"), and the report labels such points "From the news".
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


# ---- 1. A grounded Gemini answer ------------------------------------------

class WebSource(BaseModel):
    title: str = ""
    domain: str = ""  # e.g. "economynext.com", shown as the publisher
    uri: str


class SearchSupport(BaseModel):
    """A piece of the answer text and the sources that back it."""
    text: str
    source_indices: list[int]


class WebSearchResult(BaseModel):
    text: str
    sources: list[WebSource] = []
    supports: list[SearchSupport] = []
    queries: list[str] = []  # what Gemini searched for


# ---- 2. What the app keeps --------------------------------------------------

# company / market: news events. valuation: market data about the share,
# e.g. its latest price or P/E, as reported on the web (not by Python).
NewsScope = Literal["company", "market", "valuation"]
NewsStatus = Literal[
    "found",        # at least one news item with a source
    "none",         # the search worked but found nothing usable
    "unavailable",  # the search could not run (quota, outage, not configured)
]


class NewsItem(BaseModel):
    id: str                 # "news:1", cited by the agents
    scope: NewsScope        # about this company, or the market as a whole
    text: str               # one factual sentence, written by the News Researcher
    date: str | None = None  # "2026-11-12" as reported, if known
    sources: list[WebSource]


class NewsDigest(BaseModel):
    status: NewsStatus
    items: list[NewsItem] = []
    queries: list[str] = []
    searched_at: datetime
    model_used: str | None = None
    note: str | None = None  # why there is no news, shown to the user

    def get(self, news_id: str) -> NewsItem | None:
        return next((item for item in self.items if item.id == news_id), None)


class CompanyNews(BaseModel):
    """The news found by a company's most recent analysis that searched
    for news. Read from the saved run: no new search is made."""
    ticker: str
    company_name: str
    run_id: int
    created_at: datetime
    news: NewsDigest
