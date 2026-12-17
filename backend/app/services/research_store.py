"""
Save and load research runs. The only module that reads or writes the
research_runs table.
"""

from datetime import UTC

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.research_run import ResearchRun
from app.schemas.history import ResearchRunSummary, SavedResearch
from app.schemas.news import CompanyNews
from app.schemas.research import ResearchReport


class ResearchRunNotFoundError(Exception):
    """No saved research run has this id."""


def save_report(db: Session, report: ResearchReport) -> SavedResearch:
    judge = report.judge
    # The model that produced the verdict; for "insufficient evidence"
    # decided by Python there is none.
    run = ResearchRun(
        ticker=report.analysis.ticker,
        verdict=judge.verdict,
        confidence=judge.confidence,
        data_status=report.analysis.data_status,
        model_used=judge.model_used,
        report_json=report.model_dump_json(),
    )
    db.add(run)
    db.commit()
    db.refresh(run)  # load the id and created_at the database filled in
    return _to_saved(run)


def list_runs(db: Session, ticker: str, limit: int = 20) -> list[ResearchRunSummary]:
    """A company's saved runs, newest first."""
    query = (select(ResearchRun)
             .where(ResearchRun.ticker == ticker.strip().upper())
             .order_by(ResearchRun.created_at.desc(), ResearchRun.id.desc())
             .limit(limit))
    return [
        ResearchRunSummary(
            id=run.id, ticker=run.ticker, created_at=_as_utc(run.created_at),
            verdict=run.verdict, confidence=run.confidence,
            data_status=run.data_status, model_used=run.model_used,
        )
        for run in db.scalars(query)
    ]


def get_run(db: Session, run_id: int) -> SavedResearch:
    run = db.get(ResearchRun, run_id)
    if run is None:
        raise ResearchRunNotFoundError(f"No saved research with id {run_id}")
    return _to_saved(run)


def latest_news(db: Session, ticker: str | None = None) -> list[CompanyNews]:
    """The news from each company's most recent run that searched for news,
    newest first. With `ticker`, at most one entry, for that company.

    Saved reports are read one by one, newest first. That is fine for a
    few hundred runs; a large app would store news in its own table.
    """
    query = select(ResearchRun).order_by(ResearchRun.created_at.desc(),
                                         ResearchRun.id.desc())
    if ticker:
        query = query.where(ResearchRun.ticker == ticker.strip().upper())

    found: dict[str, CompanyNews] = {}
    for run in db.scalars(query):
        if run.ticker in found:
            continue
        report = ResearchReport.model_validate_json(run.report_json)
        if report.news is None:
            continue  # saved before news existed
        found[run.ticker] = CompanyNews(
            ticker=run.ticker, company_name=report.analysis.company_name,
            run_id=run.id, created_at=_as_utc(run.created_at), news=report.news,
        )
    return list(found.values())


def _to_saved(run: ResearchRun) -> SavedResearch:
    return SavedResearch(
        id=run.id,
        created_at=_as_utc(run.created_at),
        report=ResearchReport.model_validate_json(run.report_json),
    )


def _as_utc(moment):
    # SQLite does not store time zones; every time we save is UTC.
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)
