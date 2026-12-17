"""
API endpoints for the market view (home page card and News page).

GET starts a background search when the saved data is older than six
hours, so the page loads at once and the next visit shows the new data.
"""

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session, sessionmaker

from app.agents.llm_client import GeminiClient
from app.database import get_db, get_session_factory
from app.routes.companies import get_llm
from app.schemas.market import MarketState
from app.services import market_service

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("", response_model=MarketState)
def read_market(background: BackgroundTasks, db: Session = Depends(get_db),
                llm: GeminiClient | None = Depends(get_llm),
                session_factory: sessionmaker = Depends(get_session_factory)) -> MarketState:
    """Latest index levels, news and index history. Starts a search in the
    background when the saved data is out of date."""
    state = market_service.get_state(db)
    if market_service.refresh_due(state) and market_service.start_refresh():
        background.add_task(market_service.run_refresh, llm, session_factory)
        state.refreshing = True
    return state


@router.post("/refresh", response_model=MarketState, status_code=202)
def refresh_market(background: BackgroundTasks, db: Session = Depends(get_db),
                   llm: GeminiClient | None = Depends(get_llm),
                   session_factory: sessionmaker = Depends(get_session_factory)) -> MarketState:
    """Search now (the Refresh button), unless a search is already running."""
    state = market_service.get_state(db)
    if market_service.start_refresh():
        background.add_task(market_service.run_refresh, llm, session_factory)
    state.refreshing = True
    return state
