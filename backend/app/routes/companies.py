"""
API endpoints for companies.

Each endpoint is a thin layer: it calls a service and returns the result.
The services raise CompanyNotFoundError / CompanyDataError and the agents
raise LLMError subclasses; app/errors.py turns these into proper HTTP
responses, so the endpoints do not need try/except blocks.
"""

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session, sessionmaker

from app.agents.llm_client import GeminiClient
from app.database import get_db, get_session_factory
from app.schemas.company import Company, CompanySummary
from app.schemas.financial import FinancialAnalysis
from app.schemas.history import ResearchRunSummary, SavedResearch
from app.schemas.news import CompanyNews
from app.services.company_service import get_company, list_companies
from app.services.financial_service import calculate_metrics
from app.services.research_jobs import ResearchJob, create_job, current_job, run_job
from app.services.research_store import latest_news, list_runs, save_report
from app.workflows.research import run_research

router = APIRouter(prefix="/api/companies", tags=["companies"])


@router.get("", response_model=list[CompanySummary])
def read_companies() -> list[CompanySummary]:
    """All companies with data, sorted by ticker."""
    return [CompanySummary.from_company(c) for c in list_companies()]


@router.get("/{ticker}", response_model=Company)
def read_company(ticker: str) -> Company:
    """One company with every reported figure and its source."""
    return get_company(ticker)


@router.get("/{ticker}/metrics", response_model=FinancialAnalysis)
def read_metrics(ticker: str) -> FinancialAnalysis:
    """Ratios and growth rates calculated by Python, with missing information."""
    return calculate_metrics(get_company(ticker))


def get_llm() -> GeminiClient | None:
    """The Gemini client for research requests.

    None means "use the real client": run_research() creates it only when
    an agent actually needs it. Tests replace this function with one that
    returns a fake client (app.dependency_overrides).
    """
    return None


@router.post("/{ticker}/research", response_model=SavedResearch)
def research_company(ticker: str,
                     llm: GeminiClient | None = Depends(get_llm),
                     db: Session = Depends(get_db)) -> SavedResearch:
    """Run the Bull Analyst, the Bear Analyst and the Judge, and save the result.

    Makes three Gemini calls and usually takes 1-4 minutes. It is a POST
    because every run produces a new analysis. The result is research, not
    investment advice.
    """
    return save_report(db, run_research(ticker, llm))


@router.get("/{ticker}/research", response_model=list[ResearchRunSummary])
def read_research_history(ticker: str,
                          db: Session = Depends(get_db)) -> list[ResearchRunSummary]:
    """Saved research runs for a company, newest first (no AI call)."""
    company = get_company(ticker)  # 404 for unknown tickers
    return list_runs(db, company.ticker)


@router.get("/{ticker}/news", response_model=CompanyNews | None)
def read_company_news(ticker: str, db: Session = Depends(get_db)) -> CompanyNews | None:
    """The news found by the company's latest analysis (no new search).
    null when no analysis has searched for news yet."""
    company = get_company(ticker)  # 404 for unknown tickers
    news = latest_news(db, company.ticker)
    return news[0] if news else None


@router.post("/{ticker}/research/jobs", response_model=ResearchJob, status_code=202)
def start_research_job(ticker: str, background_tasks: BackgroundTasks,
                       llm: GeminiClient | None = Depends(get_llm),
                       session_factory: sessionmaker = Depends(get_session_factory),
                       ) -> ResearchJob:
    """Start an analysis in the background and return at once.

    Follow it with GET /api/research/jobs/{job_id}: each step (Python
    metrics, Bull, Bear, Judge, save) reports its progress. If an analysis
    is already running for this company, that job is returned instead.
    """
    company = get_company(ticker)  # unknown tickers fail now (404), not later
    job, is_new = create_job(company.ticker)
    if is_new:
        background_tasks.add_task(run_job, job.id, llm, session_factory)
    return job


@router.get("/{ticker}/research/job", response_model=ResearchJob | None)
def read_current_job(ticker: str) -> ResearchJob | None:
    """The analysis running for this company right now, or null. Lets the
    page pick up the progress again after the user navigated away."""
    return current_job(get_company(ticker).ticker)
