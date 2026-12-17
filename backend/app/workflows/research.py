"""
The full research workflow for one company:

    load data -> calculate metrics -> Bull -> Bear -> Judge

This is the single function the API calls. The Bull and Bear
run one after the other, not in parallel, to keep the code simple and to
stay well within Gemini's rate limits.

`on_progress` is called as each step starts and finishes, so a background
job can show the user which agent is working (see services/research_jobs.py).
"""

from collections.abc import Callable
from typing import Literal

from app.agents.analysts import run_bear_analyst, run_bull_analyst
from app.agents.judge import run_judge
from app.agents.llm_client import GeminiClient
from app.schemas.agents import AnalystReport
from app.schemas.research import ResearchReport
from app.services.company_service import get_company
from app.services.financial_service import calculate_metrics

StepKey = Literal["metrics", "bull", "bear", "judge", "save"]
StepStatus = Literal["pending", "running", "done", "failed"]
# on_progress(step, status, detail)
ProgressCallback = Callable[[StepKey, StepStatus, str | None], None]


def _ignore(step: StepKey, status: StepStatus, detail: str | None) -> None:
    pass


def run_research(ticker: str, llm: GeminiClient | None = None,
                 on_progress: ProgressCallback = _ignore) -> ResearchReport:
    """Raises CompanyNotFoundError / CompanyDataError for bad tickers or data,
    and LLMError subclasses when Gemini fails."""
    on_progress("metrics", "running", None)
    analysis = calculate_metrics(get_company(ticker))
    with_value = sum(m.value is not None for m in analysis.metrics)
    on_progress("metrics", "done",
                f"{with_value} of {len(analysis.metrics)} metrics have a value")

    # Only create the real client when at least one agent will need it.
    if llm is None and with_value:
        llm = GeminiClient()

    on_progress("bull", "running", None)
    bull = run_bull_analyst(analysis, llm)
    on_progress("bull", "done", _citation_result(bull))

    on_progress("bear", "running", None)
    bear = run_bear_analyst(analysis, llm)
    on_progress("bear", "done", _citation_result(bear))

    on_progress("judge", "running", None)
    judge = run_judge(analysis, bull, bear, llm)
    verdict = judge.verdict.replace("_", " ").capitalize()
    on_progress("judge", "done", f"{verdict}, {judge.confidence} confidence")

    return ResearchReport(analysis=analysis, bull=bull, bear=bear, judge=judge)


def _citation_result(report: AnalystReport) -> str:
    accepted, rejected = len(report.points), len(report.rejected_points)
    return (f"{accepted} point{'s' * (accepted != 1)} passed the citation check"
            + (f", {rejected} rejected" if rejected else ""))
