"""
The News Researcher: finds recent news about a company and the Colombo
Stock Exchange with Google Search, before the Bull and Bear start.

Flow of run_news_researcher():
1. Ask Gemini, with Google Search switched on, for recent news written as
   one line per item: "- [COMPANY] 2026-11-12: one factual sentence".
2. Python turns each line into a NewsItem and keeps it ONLY if Google
   returned at least one source page supporting that line.
3. Any failure (quota, outage, no sources) gives a digest with no items and
   a note. The analysis then continues with the financial figures only:
   news is useful context, never a reason to stop.
"""

import logging
import re
from datetime import UTC, date, datetime

from app.agents.llm_client import GeminiClient, LLMError
from app.schemas.financial import FinancialAnalysis
from app.schemas.news import NewsDigest, NewsItem, WebSearchResult, WebSource

logger = logging.getLogger(__name__)

MAX_COMPANY_ITEMS = 6
MAX_MARKET_ITEMS = 3
MAX_VALUATION_ITEMS = 4
MONTHS_BACK = 3

NEWS_RULES = """\
You are the News Researcher in a research tool for companies listed on the
Colombo Stock Exchange (CSE) in Sri Lanka. Search the web for recent news.

Rules you must follow:
1. Report only news you found in your search results. Never invent or
   guess an event, a date or a figure.
2. Each item is one factual sentence: what happened, not an opinion.
   No buy, sell or hold views, price targets or predictions.
3. Prefer reliable publishers: the CSE, the company itself, Reuters,
   EconomyNext, Daily FT, The Sunday Times, Daily Mirror, LBO.
4. Write every item on its own line, exactly in this format:
   - [COMPANY] YYYY-MM-DD: sentence
   - [MARKET] YYYY-MM-DD: sentence
   - [VALUATION] YYYY-MM-DD: sentence
   [VALUATION] lines give the latest market data for the company's share,
   one fact per line with its date: share price, price-to-earnings ratio,
   price-to-book ratio, dividend yield. Copy the figures exactly as your
   sources give them; leave out any you cannot find.
   Use "undated" instead of the date if you do not know it. Write nothing
   else: no title, no introduction, no summary.
5. If you find nothing relevant, write: NONE
"""

# "- [COMPANY] 2026-11-12: Dialog completed ..." (date optional)
_LINE = re.compile(
    r"^\s*[-*•]\s*\[(COMPANY|MARKET|VALUATION)\]\s*"
    r"(?:(\d{4}-\d{2}-\d{2})|undated)?\s*[:\-–]?\s*(.+?)\s*$",
    re.IGNORECASE,
)

UNAVAILABLE_NOTE = ("The news search was unavailable, so this analysis uses the "
                    "financial figures only.")


def run_news_researcher(analysis: FinancialAnalysis, llm: GeminiClient | None,
                        today: date | None = None) -> NewsDigest:
    """Recent news for one company and the market. Never raises."""
    now = datetime.now(UTC)
    if llm is None:
        return NewsDigest(status="unavailable", searched_at=now,
                          note="No AI analysis was needed, so no news was searched.")
    try:
        result = llm.search_web(system_instruction=NEWS_RULES,
                                prompt=build_news_prompt(analysis, today or now.date()))
    except LLMError as error:
        logger.warning("News search failed: %s", error)
        return NewsDigest(status="unavailable", searched_at=now, note=UNAVAILABLE_NOTE)

    items = extract_news_items(result)
    return NewsDigest(
        status="found" if items else "none",
        items=items,
        queries=result.queries,
        searched_at=now,
        model_used=llm.last_model_used,
        note=None if items else "No recent news with a source was found.",
    )


def build_news_prompt(analysis: FinancialAnalysis, today: date) -> str:
    return (
        f"Today is {today.isoformat()}. Find news from the last {MONTHS_BACK} months about "
        f"{analysis.company_name} (CSE ticker {analysis.ticker}), and about the "
        f"Colombo Stock Exchange market as a whole, and the latest market data for its "
        f"share. Give at most {MAX_COMPANY_ITEMS} [COMPANY] items, {MAX_MARKET_ITEMS} "
        f"[MARKET] items and {MAX_VALUATION_ITEMS} [VALUATION] items, newest first."
    )


def extract_news_items(result: WebSearchResult) -> list[NewsItem]:
    """News items from the answer text, each with the sources Google
    returned for it. Lines without a source are dropped."""
    items: list[NewsItem] = []
    limits = {"company": MAX_COMPANY_ITEMS, "market": MAX_MARKET_ITEMS,
              "valuation": MAX_VALUATION_ITEMS}
    counts = dict.fromkeys(limits, 0)
    for line in result.text.splitlines():
        match = _LINE.match(line)
        if not match:
            continue
        scope = match.group(1).lower()
        sentence = match.group(3).strip()
        sources = _sources_for(line, result)
        if not sources or not sentence or counts[scope] >= limits[scope]:
            continue
        counts[scope] += 1
        items.append(NewsItem(id=f"news:{len(items) + 1}", scope=scope, text=sentence,
                              date=match.group(2), sources=sources))
    return items


def _sources_for(line: str, result: WebSearchResult) -> list[WebSource]:
    """The web pages backing any part of this line, without duplicates."""
    found: dict[str, WebSource] = {}
    for support in result.supports:
        segment = support.text.strip()
        if not segment or (segment not in line and line.strip() not in segment):
            continue
        for index in support.source_indices:
            if 0 <= index < len(result.sources) and result.sources[index].uri:
                source = result.sources[index]
                found.setdefault(source.uri, source)
    return list(found.values())


def describe_news(items: list[NewsItem]) -> str:
    """The news section of the agents' prompts."""
    if not items:
        return "NEWS: none available. Use the figures only."
    lines = ["NEWS AND MARKET DATA (from the web, not audited and not calculated by "
             "Python; cite by id, e.g. news:1. Scope 'valuation' = share price and "
             "valuation data):"]
    for item in items:
        publishers = ", ".join(sorted({s.domain or s.title for s in item.sources}))
        lines.append(f"- {item.id} | {item.scope} | {item.date or 'undated'} | "
                     f"{item.text} (source: {publishers})")
    return "\n".join(lines)
