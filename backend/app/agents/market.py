"""
The Market Researcher: today's Colombo Stock Exchange index levels and the
latest market news, found with Google Search.

Like the News Researcher (agents/news.py), Gemini writes one line per fact
and Python keeps a line only if Google returned a source page for it.
Index levels are parsed by Python from those lines; nothing is estimated.
"""

import re
from datetime import UTC, date, datetime

from app.agents.llm_client import GeminiClient
from app.agents.news import sources_for
from app.schemas.market import IndexReading, MarketBrief, MarketNewsItem
from app.schemas.news import WebSearchResult

MAX_NEWS = 8

MARKET_RULES = """\
You are the Market Researcher in a research tool for the Colombo Stock
Exchange (CSE) in Sri Lanka. Search the web for the latest market data
and news.

Rules you must follow:
1. Report only what you found in your search results. Never invent or
   estimate a figure, a date or an event.
2. Give the latest close (or latest reported level) of the two main
   indices, each on its own line, exactly in this format:
   - [INDEX] ASPI | YYYY-MM-DD | level | change in points | change in %
   - [INDEX] S&P SL20 | YYYY-MM-DD | level | change in points | change in %
   Write numbers without commas or units, e.g. 20998.53 | -0.63 | -0.003.
   Write "n/a" for a change you cannot find. Leave out an index you
   cannot find.
3. Then the latest market news, newest first, one factual sentence each:
   - [NEWS] YYYY-MM-DD | topic | sentence
   topic is one of: market, banking, telecom, earnings, economy, policy,
   company, other. Use "undated" if you do not know the date.
4. No buy, sell or hold views, price targets or predictions.
5. Write nothing else: no title, no introduction, no summary.
"""

_INDEX = re.compile(
    r"^\s*[-*•]\s*\[INDEX\]\s*(ASPI|S&P SL20)\s*\|\s*(\d{4}-\d{2}-\d{2})\s*\|"
    r"\s*([-\d.,]+)\s*\|\s*([-+\d.,]+|n/a)\s*\|\s*([-+\d.,]+|n/a)%?\s*$",
    re.IGNORECASE,
)
_NEWS = re.compile(
    r"^\s*[-*•]\s*\[NEWS\]\s*(\d{4}-\d{2}-\d{2}|undated)\s*\|\s*([a-z]+)\s*\|\s*(.+?)\s*$",
    re.IGNORECASE,
)
_TOPICS = {"market", "banking", "telecom", "earnings", "economy", "policy", "company", "other"}


def run_market_researcher(llm: GeminiClient, today: date | None = None) -> MarketBrief:
    """Search once and return what has a source. Raises LLMError subclasses
    when Gemini fails; the caller decides what to show."""
    today = today or datetime.now(UTC).date()
    result = llm.search_web(
        system_instruction=MARKET_RULES,
        prompt=(f"Today is {today.isoformat()}. Find the latest ASPI and S&P SL20 levels "
                f"and at most {MAX_NEWS} news items from the last two weeks about the "
                "Colombo Stock Exchange, listed companies and the Sri Lankan economy."),
    )
    brief = parse_market_result(result)
    brief.model_used = llm.last_model_used
    return brief


def parse_market_result(result: WebSearchResult) -> MarketBrief:
    indices: dict[str, IndexReading] = {}
    news: list[MarketNewsItem] = []
    for line in result.text.splitlines():
        sources = sources_for(line, result)
        if not sources:
            continue
        if match := _INDEX.match(line):
            name = "ASPI" if match.group(1).upper() == "ASPI" else "S&P SL20"
            value = _number(match.group(3))
            if value is None or value <= 0 or name in indices:
                continue
            indices[name] = IndexReading(index=name, date=match.group(2), value=value,
                                         change=_number(match.group(4)),
                                         change_percent=_number(match.group(5)),
                                         sources=sources)
        elif (match := _NEWS.match(line)) and len(news) < MAX_NEWS:
            topic = match.group(2).lower()
            news.append(MarketNewsItem(
                id=f"market:{len(news) + 1}",
                date=None if match.group(1).lower() == "undated" else match.group(1),
                topic=topic if topic in _TOPICS else "other",
                text=match.group(3), sources=sources))
    return MarketBrief(searched_at=datetime.now(UTC), indices=list(indices.values()),
                       news=news, queries=result.queries)


def _number(text: str) -> float | None:
    try:
        return float(text.replace(",", "").replace("+", ""))
    except ValueError:
        return None  # "n/a"
