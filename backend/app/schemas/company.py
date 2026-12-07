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


class FinancialPeriod(BaseModel):
    """One reporting period (for the MVP: one financial year)."""

    label: str = Field(min_length=1, examples=["FY2024/25"])
    period_end: date
    period_type: Literal["annual"] = "annual"
    source: SourceReference
    # Figure name -> value. Use null for a figure you could not find.
    figures: dict[str, float | None]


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
