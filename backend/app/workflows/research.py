"""
The full research workflow for one company:

    load data -> calculate metrics -> Bull -> Bear -> Judge

This is the single function the API will call (Day 6). The Bull and Bear
run one after the other, not in parallel, to keep the code simple and to
stay well within Gemini's rate limits.
"""

from app.agents.analysts import run_bear_analyst, run_bull_analyst
from app.agents.judge import run_judge
from app.agents.llm_client import GeminiClient
from app.schemas.research import ResearchReport
from app.services.company_service import get_company
from app.services.financial_service import calculate_metrics


def run_research(ticker: str, llm: GeminiClient | None = None) -> ResearchReport:
    """Raises CompanyNotFoundError / CompanyDataError for bad tickers or data,
    and LLMError subclasses when Gemini fails."""
    analysis = calculate_metrics(get_company(ticker))

    # Only create the real client when at least one agent will need it.
    if llm is None and any(m.value is not None for m in analysis.metrics):
        llm = GeminiClient()

    bull = run_bull_analyst(analysis, llm)
    bear = run_bear_analyst(analysis, llm)
    judge = run_judge(analysis, bull, bear, llm)
    return ResearchReport(analysis=analysis, bull=bull, bear=bear, judge=judge)
