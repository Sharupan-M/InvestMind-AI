"""
The market view: today's index levels and market news, searched at most
every few hours and shared by every visitor.

- get_state(): the latest saved brief, the index history and whether a
  search is running. Never searches by itself.
- refresh_due(): whether a visitor's page view should start a new search
  (the saved brief is old, nothing is running, and the last failure was
  not too recent, so a used-up quota is not hammered).
- run_refresh(): the background work: search, save, remember any error.
"""

import logging
import threading
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.agents.llm_client import GeminiClient
from app.agents.market import run_market_researcher
from app.errors import describe_error
from app.models.market_brief import MarketBriefRow
from app.schemas.market import IndexPoint, MarketBrief, MarketState

logger = logging.getLogger(__name__)

REFRESH_EVERY = timedelta(hours=6)
RETRY_AFTER_FAILURE = timedelta(minutes=30)

_lock = threading.Lock()
_status = {"refreshing": False, "last_failure": None, "last_error": None}


def get_state(db: Session) -> MarketState:
    rows = list(db.scalars(select(MarketBriefRow).order_by(MarketBriefRow.created_at)))
    briefs = [MarketBrief.model_validate_json(row.brief_json) for row in rows]
    with _lock:
        return MarketState(brief=briefs[-1] if briefs else None,
                           history=index_history(briefs),
                           refreshing=_status["refreshing"],
                           last_error=_status["last_error"])


def index_history(briefs: list[MarketBrief]) -> dict[str, list[IndexPoint]]:
    """One point per index per trading day; a later search of the same day
    replaces the earlier value. Oldest first, ready for a chart."""
    by_index: dict[str, dict[str, float]] = {}
    for brief in briefs:  # oldest first, so later values win
        for reading in brief.indices:
            by_index.setdefault(reading.index, {})[reading.date] = reading.value
    return {name: [IndexPoint(date=d, value=v) for d, v in sorted(days.items())]
            for name, days in by_index.items()}


def refresh_due(state: MarketState, now: datetime | None = None) -> bool:
    now = now or datetime.now(UTC)
    with _lock:
        if _status["refreshing"]:
            return False
        failed = _status["last_failure"]
    if failed and now - failed < RETRY_AFTER_FAILURE:
        return False
    return state.brief is None or now - state.brief.searched_at >= REFRESH_EVERY


def start_refresh() -> bool:
    """Mark a search as running. False if one is already running."""
    with _lock:
        if _status["refreshing"]:
            return False
        _status["refreshing"] = True
        return True


def run_refresh(llm: GeminiClient | None, session_factory: sessionmaker,
                make_client: Callable[[], GeminiClient] = GeminiClient) -> None:
    """Search and save. Call start_refresh() first. Runs in the background."""
    error = None
    try:
        brief = run_market_researcher(llm or make_client())
        if not brief.indices and not brief.news:
            error = "The search found no market data with a source. Try again later."
        else:
            with session_factory() as db:
                db.add(MarketBriefRow(brief_json=brief.model_dump_json()))
                db.commit()
    except Exception as exc:  # the flag must always be cleared
        _, error = describe_error(exc)
    with _lock:
        _status["refreshing"] = False
        _status["last_error"] = error
        _status["last_failure"] = datetime.now(UTC) if error else None
    if error:
        logger.warning("Market refresh failed: %s", error)


def reset_status() -> None:
    """For tests."""
    with _lock:
        _status.update(refreshing=False, last_failure=None, last_error=None)
