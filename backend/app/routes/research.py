"""
API endpoints for one saved research run, and for following an analysis
that is still running (a background job).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.history import SavedResearch
from app.services.research_jobs import ResearchJob, get_job
from app.services.research_store import ResearchRunNotFoundError, get_run

router = APIRouter(prefix="/api/research", tags=["research"])


# Declared before /{run_id}, so "jobs" is not read as a run id.
@router.get("/jobs/{job_id}", response_model=ResearchJob)
def read_job(job_id: str) -> ResearchJob:
    """Progress of a running analysis, step by step. When `status` is
    "done", `run_id` is the saved report; when "failed", `error` says why."""
    job = get_job(job_id)
    if job is None:
        # Jobs live in memory; after a server restart they are gone.
        raise ResearchRunNotFoundError(f"No analysis job with id {job_id}")
    return job


@router.get("/{run_id}", response_model=SavedResearch)
def read_saved_research(run_id: int, db: Session = Depends(get_db)) -> SavedResearch:
    """A complete saved report, exactly as it was produced (no AI call)."""
    return get_run(db, run_id)
