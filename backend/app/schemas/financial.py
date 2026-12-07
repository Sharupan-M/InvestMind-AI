"""
Pydantic schemas for the calculated financial analysis.

Every number the AI agents see is a `MetricResult`. Each one has a unique
`id` such as "roe@FY2024/25". From Day 4 on, the agents must cite these ids
as evidence, and Python checks that every cited id really exists.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel

from app.schemas.company import AmountUnit, DataStatus, IndustryType, SourceReference
from app.schemas.financial_fields import MetricUnit

# reported       -> copied from the report (e.g. revenue, EPS)
# calculated     -> computed by Python from reported figures
# missing_data   -> could not be calculated because an input is missing
# not_meaningful -> could be calculated but would be misleading
#                   (e.g. ROE when equity is negative)
MetricStatus = Literal["reported", "calculated", "missing_data", "not_meaningful"]


class MetricResult(BaseModel):
    id: str  # "<key>@<period>", unique within one analysis
    key: str  # e.g. "roe"
    label: str  # e.g. "Return on equity"
    period: str  # e.g. "FY2024/25"
    value: float | None
    unit: MetricUnit
    status: MetricStatus
    formula: str | None = None  # how Python calculated it
    note: str | None = None  # why a value is missing or not meaningful


class PeriodInfo(BaseModel):
    label: str
    period_end: date
    period_type: Literal["annual", "interim"]
    months: int
    source: SourceReference


class FinancialAnalysis(BaseModel):
    ticker: str
    company_name: str
    industry_type: IndustryType
    amount_unit: AmountUnit
    data_status: DataStatus
    periods: list[PeriodInfo]  # oldest first
    metrics: list[MetricResult]
    missing_information: list[str]

    def get_metric(self, metric_id: str) -> MetricResult | None:
        """Find a metric by id, e.g. analysis.get_metric("roe@FY2024/25")."""
        return next((m for m in self.metrics if m.id == metric_id), None)
