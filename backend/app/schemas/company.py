"""
Pydantic schemas for a company and its collected financial data.

Each file in datasets/companies/ (e.g. DIAL.json) must match the `Company`
shape below. Pydantic checks this automatically when the file is loaded, so
a typo or a missing source is reported immediately instead of producing a
silently wrong analysis later.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl, model_validator

from app.schemas.financial_fields import fields_for

IndustryType = Literal["standard", "bank"]

# template -> company listed, no figures entered yet
# draft    -> figures entered, not yet double-checked against the report
# verified -> figures double-checked against the source document
DataStatus = Literal["template", "draft", "verified"]

# The unit all "lkr" figures in a file are written in. Use what the annual
# report uses, so you can copy numbers without converting them.
AmountUnit = Literal["LKR", "LKR thousands", "LKR millions"]


class SourceReference(BaseModel):
    """Where a period's figures came from. Required for every period."""

    document: str = Field(min_length=1, examples=["Annual Report 2024/25"])
    url: HttpUrl | None = None
    pages: str | None = Field(default=None, examples=["212-215"])
    published_date: date | None = None
    collected_date: date
    # Annual reports are audited; interim (quarterly) reports usually are not.
    audited: bool | None = None
    # How any figure was read, e.g. when two printed lines had to be added up.
    notes: str | None = None


class FinancialPeriod(BaseModel):
    """One reporting period: a full financial year or an interim period.

    Interim example: the 9 months ended 30 September 2026 is
    period_type "interim", months 9, period_end 2026-09-30.
    """

    label: str = Field(min_length=1, examples=["FY2024/25", "9M Sep 2026"])
    period_end: date
    period_type: Literal["annual", "interim"] = "annual"
    # How many months the income statement figures cover.
    months: int = 12
    source: SourceReference
    # Figure name -> value. Use null for a figure you could not find.
    figures: dict[str, float | None]

    @model_validator(mode="after")
    def check_months(self) -> "FinancialPeriod":
        if self.period_type == "annual" and self.months != 12:
            raise ValueError(f"{self.label}: an annual period must have months = 12")
        if self.period_type == "interim" and self.months not in (3, 6, 9):
            raise ValueError(f"{self.label}: an interim period must have months = 3, 6 or 9")
        return self

    @property
    def comparison_group(self) -> str:
        """Periods can only be compared with others in the same group,
        e.g. "interim-9" with "interim-9", never with "annual-12"."""
        return f"{self.period_type}-{self.months}"


class Company(BaseModel):
    ticker: str = Field(pattern=r"^[A-Z]{2,6}$", examples=["DIAL"])
    cse_symbol: str = Field(examples=["DIAL.N0000"])
    name: str = Field(min_length=1)
    sector: str = Field(min_length=1)
    industry_type: IndustryType
    overview: str = ""
    currency: Literal["LKR"] = "LKR"
    unit: AmountUnit
    data_status: DataStatus
    periods: list[FinancialPeriod] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_periods(self) -> "Company":
        """Extra rules that involve more than one field."""
        allowed = fields_for(self.industry_type)
        seen_labels: set[str] = set()

        for period in self.periods:
            unknown = set(period.figures) - set(allowed)
            if unknown:
                raise ValueError(
                    f"Period {period.label}: unknown figure name(s) {sorted(unknown)} "
                    f"for a '{self.industry_type}' company. "
                    f"Allowed names: {sorted(allowed)}"
                )
            if period.label in seen_labels:
                raise ValueError(f"Period label {period.label} appears more than once")
            seen_labels.add(period.label)

        if self.data_status != "template" and not self.periods:
            raise ValueError(
                f"data_status is '{self.data_status}' but no periods have been entered"
            )
        return self


class CompanySummary(BaseModel):
    """The short version of a company, for the company list page."""
    ticker: str
    cse_symbol: str
    name: str
    sector: str
    industry_type: IndustryType
    data_status: DataStatus
    period_count: int
    latest_period: str | None  # label of the most recent period, if any

    @classmethod
    def from_company(cls, company: Company) -> "CompanySummary":
        latest = max(company.periods, key=lambda p: p.period_end, default=None)
        return cls(
            ticker=company.ticker,
            cse_symbol=company.cse_symbol,
            name=company.name,
            sector=company.sector,
            industry_type=company.industry_type,
            data_status=company.data_status,
            period_count=len(company.periods),
            latest_period=latest.label if latest else None,
        )
