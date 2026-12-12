"""The complete research result for one company: data plus all three agents."""

from pydantic import BaseModel

from app.schemas.agents import AnalystReport, JudgeReport
from app.schemas.financial import FinancialAnalysis


class ResearchReport(BaseModel):
    analysis: FinancialAnalysis  # the Python-calculated numbers
    bull: AnalystReport
    bear: AnalystReport
    judge: JudgeReport
