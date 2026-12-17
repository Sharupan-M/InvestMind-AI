"""
Research analyses as background jobs, so the page can show live progress.

An analysis takes minutes. Instead of one long request, the API starts a
job and answers at once with its id; the page then asks for the job's
state every second or two and shows which agent is working.

Jobs are kept in memory: they are only needed while an analysis runs and
shortly after. The finished report itself is saved in the database like
any other run. Restarting the server forgets jobs (not saved runs).
"""

import threading
import uuid
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel
from sqlalchemy.orm import sessionmaker

from app.agents.llm_client import GeminiClient
from app.errors import describe_error
from app.services.research_store import save_report
from app.workflows.research import StepKey, StepStatus, run_research

JobStatus = Literal["running", "done", "failed"]

# The steps in order, with who does them. Shown as the agent timeline.
STEP_LABELS: dict[StepKey, tuple[str, str]] = {
    "metrics": ("Python", "Calculating ratios and growth"),
    "news": ("News Researcher", "Searching recent news"),
    "bull": ("Bull Analyst", "Building the case for"),
    "bear": ("Bear Analyst", "Building the case against"),
    "judge": ("Judge", "Weighing both cases"),
    "save": ("Python", "Saving the report"),
}

MAX_JOBS_KEPT = 50


class JobStep(BaseModel):
    key: StepKey
    actor: str
    label: str
    status: StepStatus = "pending"
    detail: str | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None


class ResearchJob(BaseModel):
    id: str
    ticker: str
    status: JobStatus = "running"
    created_at: datetime
    steps: list[JobStep]
    run_id: int | None = None  # the saved run, once finished
    error: str | None = None   # a message for the user, if it failed


_jobs: dict[str, ResearchJob] = {}
_lock = threading.Lock()


def create_job(ticker: str) -> tuple[ResearchJob, bool]:
    """Register a new job, or return the one already running for this
    company (pressing Run twice must not start two analyses).
    Returns (job, is_new)."""
    with _lock:
        running = _running_job(ticker)
        if running:
            return running.model_copy(deep=True), False
        job = ResearchJob(
            id=uuid.uuid4().hex[:12], ticker=ticker, created_at=datetime.now(UTC),
            steps=[JobStep(key=key, actor=actor, label=label)
                   for key, (actor, label) in STEP_LABELS.items()],
        )
        _jobs[job.id] = job
        _forget_old_jobs()
        return job.model_copy(deep=True), True


def get_job(job_id: str) -> ResearchJob | None:
    with _lock:
        job = _jobs.get(job_id)
        return job.model_copy(deep=True) if job else None


def current_job(ticker: str) -> ResearchJob | None:
    """The analysis running for a company right now, if any."""
    with _lock:
        job = _running_job(ticker)
        return job.model_copy(deep=True) if job else None


def run_job(job_id: str, llm: GeminiClient | None,
            session_factory: sessionmaker) -> None:
    """Do the work of a job. Runs in the background after the response."""
    job = get_job(job_id)
    if job is None or job.status != "running":
        return

    def progress(step: StepKey, status: StepStatus, detail: str | None) -> None:
        _update_step(job_id, step, status, detail)

    try:
        report = run_research(job.ticker, llm, on_progress=progress)
        progress("save", "running", None)
        with session_factory() as db:
            saved = save_report(db, report)
        progress("save", "done", f"Saved as run {saved.id}")
        _finish(job_id, run_id=saved.id)
    except Exception as error:  # every failure must end the job, not hang it
        _, message = describe_error(error)
        _finish(job_id, error=message)


# ---- internal --------------------------------------------------------------

def _running_job(ticker: str) -> ResearchJob | None:
    return next((j for j in _jobs.values()
                 if j.ticker == ticker and j.status == "running"), None)


def _update_step(job_id: str, key: StepKey, status: StepStatus,
                 detail: str | None) -> None:
    now = datetime.now(UTC)
    with _lock:
        step = next(s for s in _jobs[job_id].steps if s.key == key)
        step.status = status
        step.detail = detail
        if status == "running":
            step.started_at = now
        else:
            step.finished_at = now


def _finish(job_id: str, run_id: int | None = None, error: str | None = None) -> None:
    now = datetime.now(UTC)
    with _lock:
        job = _jobs[job_id]
        job.run_id, job.error = run_id, error
        job.status = "failed" if error else "done"
        for step in job.steps:
            if step.status == "running":  # the step that was interrupted
                step.status, step.finished_at = "failed", now


def _forget_old_jobs() -> None:
    """Keep memory use bounded: drop the oldest finished jobs."""
    excess = len(_jobs) - MAX_JOBS_KEPT
    finished = sorted((j for j in _jobs.values() if j.status != "running"),
                      key=lambda j: j.created_at)
    for job in finished[:max(excess, 0)]:
        del _jobs[job.id]


def clear_jobs() -> None:
    """For tests."""
    with _lock:
        _jobs.clear()
