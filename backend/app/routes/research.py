"""
API endpoint for reading one saved research run by its id.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.history import SavedResearch
from app.services.research_store import get_run

router = APIRouter(prefix="/api/research", tags=["research"])


@router.get("/{run_id}", response_model=SavedResearch)
def read_saved_research(run_id: int, db: Session = Depends(get_db)) -> SavedResearch:
    """A complete saved report, exactly as it was produced (no AI call)."""
    return get_run(db, run_id)
