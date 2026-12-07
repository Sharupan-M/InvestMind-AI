"""
Financial ratio calculations, done in Python with Pandas.

Rule of the project: the AI never calculates numbers. This module turns the
reported figures into ratios and growth rates, and explains every value it
could NOT calculate, so the agents can talk about missing information
instead of guessing.

How it works:
1. build_figures_table() puts the figures into a Pandas DataFrame:
   one row per period (oldest first), one column per figure.
2. Ratios are column-by-column divisions, e.g. net_profit / revenue.
3. Growth compares each period with the previous period of the SAME
   length (9 months with 9 months, full year with full year), using
   groupby(...).shift(1).
4. Every value becomes a MetricResult with a status and, if needed, a note.
"""

from dataclasses import dataclass

import pandas as pd

from app.schemas.company import Company
from app.schemas.financial import FinancialAnalysis, MetricResult, PeriodInfo
from app.schemas.financial_fields import MetricUnit, fields_for


@dataclass(frozen=True)
class RatioDefinition:
    key: str
    label: str
    numerator: str
    denominator: str
    unit: MetricUnit  # "percent" values are multiplied by 100
    formula: str
    # True when a part-year profit is divided by a balance-sheet amount
    # (ROE, ROA). For interim periods such a ratio is not a yearly return.
    profit_over_balance: bool = False


@dataclass(frozen=True)
class GrowthDefinition:
    key: str
    label: str
    field: str


STANDARD_RATIOS = [
    RatioDefinition("net_profit_margin", "Net profit margin", "net_profit", "revenue",
                    "percent", "net_profit ÷ revenue × 100"),
    RatioDefinition("roe", "Return on equity", "net_profit", "total_equity",
                    "percent", "net_profit ÷ closing shareholders' equity × 100",
                    profit_over_balance=True),
    RatioDefinition("roa", "Return on assets", "net_profit", "total_assets",
                    "percent", "net_profit ÷ closing total assets × 100",
                    profit_over_balance=True),
    RatioDefinition("debt_to_equity", "Debt to equity", "total_borrowings", "total_equity",
                    "ratio", "total_borrowings ÷ shareholders' equity"),
    RatioDefinition("current_ratio", "Current ratio", "current_assets", "current_liabilities",
                    "ratio", "current_assets ÷ current_liabilities"),
]

STANDARD_GROWTH = [
    GrowthDefinition("revenue_growth", "Revenue growth", "revenue"),
    GrowthDefinition("net_profit_growth", "Net profit growth", "net_profit"),
    GrowthDefinition("eps_growth", "EPS growth", "eps"),
]

# Banks are judged on different ratios: they have no "current assets",
# and customer deposits are liabilities by design, so debt-to-equity and
# the current ratio would be misleading.
BANK_RATIOS = [
    RatioDefinition("roe", "Return on equity", "net_profit", "total_equity",
                    "percent", "net_profit ÷ closing shareholders' equity × 100",
                    profit_over_balance=True),
    RatioDefinition("roa", "Return on assets", "net_profit", "total_assets",
                    "percent", "net_profit ÷ closing total assets × 100",
                    profit_over_balance=True),
    RatioDefinition("cost_to_income", "Cost to income", "operating_expenses",
                    "total_operating_income", "percent",
                    "operating_expenses ÷ total_operating_income × 100"),
    RatioDefinition("loans_to_deposits", "Loans to deposits", "gross_loans",
                    "customer_deposits", "percent",
                    "gross_loans ÷ customer_deposits × 100"),
    RatioDefinition("equity_to_assets", "Equity to assets", "total_equity", "total_assets",
                    "percent", "shareholders' equity ÷ total assets × 100"),
]

BANK_GROWTH = [
    GrowthDefinition("net_interest_income_growth", "Net interest income growth",
                     "net_interest_income"),
    GrowthDefinition("net_profit_growth", "Net profit growth", "net_profit"),
    GrowthDefinition("loan_growth", "Loan growth", "gross_loans"),
    GrowthDefinition("deposit_growth", "Deposit growth", "customer_deposits"),
    GrowthDefinition("eps_growth", "EPS growth", "eps"),
]

# Consecutive financial years end about 365 days apart. Anything outside this
# range means a year is missing, so year-on-year growth would be wrong.
CONSECUTIVE_YEAR_DAYS = range(330, 401)


def build_figures_table(company: Company) -> pd.DataFrame:
    """One row per period (oldest first), one column per allowed figure.

    Figures that are null or not entered become NaN ("not a number"),
    which is how Pandas marks a missing value.
    """
    columns = list(fields_for(company.industry_type))
    periods = sorted(company.periods, key=lambda p: p.period_end)
    rows = [{name: p.figures.get(name) for name in columns} for p in periods]
    return pd.DataFrame(
        rows,
        index=pd.Index([p.label for p in periods], name="period"),
        columns=columns,
        dtype="float64",
    )


def calculate_metrics(company: Company) -> FinancialAnalysis:
    """Calculate every metric for a company. This is the main entry point."""
    table = build_figures_table(company)
    periods = sorted(company.periods, key=lambda p: p.period_end)
    # Facts about each period (not figures), in the same row order as table.
    period_info = pd.DataFrame(
        {
            "period_end": pd.to_datetime([p.period_end for p in periods]),
            "group": [p.comparison_group for p in periods],
            "months": [p.months for p in periods],
        },
        index=table.index,
    )

    if company.industry_type == "bank":
        ratio_defs, growth_defs = BANK_RATIOS, BANK_GROWTH
    else:
        ratio_defs, growth_defs = STANDARD_RATIOS, STANDARD_GROWTH

    metrics = (
        _reported_figures(table, company)
        + _ratios(table, period_info, ratio_defs)
        + _growth(table, period_info, growth_defs)
    )

    return FinancialAnalysis(
        ticker=company.ticker,
        company_name=company.name,
        industry_type=company.industry_type,
        amount_unit=company.unit,
        data_status=company.data_status,
        periods=[
            PeriodInfo(label=p.label, period_end=p.period_end,
                       period_type=p.period_type, months=p.months, source=p.source)
            for p in periods
        ],
        metrics=metrics,
        missing_information=_missing_information(company, table),
    )


def _reported_figures(table: pd.DataFrame, company: Company) -> list[MetricResult]:
    """Turn each raw figure into a MetricResult so agents can cite it too."""
    results = []
    for key, definition in fields_for(company.industry_type).items():
        for period in table.index:
            value = table.at[period, key]
            missing = pd.isna(value)
            results.append(MetricResult(
                id=f"{key}@{period}",
                key=key,
                label=definition.label,
                period=period,
                value=None if missing else float(value),
                unit=definition.unit,
                status="missing_data" if missing else "reported",
                note="Not found in the source document" if missing else None,
            ))
    return results


def _ratios(
    table: pd.DataFrame,
    period_info: pd.DataFrame,
    definitions: list[RatioDefinition],
) -> list[MetricResult]:
    results = []
    for d in definitions:
        numerators = table[d.numerator]
        denominators = table[d.denominator]
        values = numerators / denominators  # whole column at once
        if d.unit == "percent":
            values = values * 100

        for period in table.index:
            numerator, denominator = numerators[period], denominators[period]
            value, status, note = None, "calculated", None

            if pd.isna(numerator) or pd.isna(denominator):
                missing = [name for name, v in
                           [(d.numerator, numerator), (d.denominator, denominator)]
                           if pd.isna(v)]
                status, note = "missing_data", f"Missing: {', '.join(missing)}"
            elif denominator <= 0:
                status = "not_meaningful"
                note = f"{d.denominator} is zero or negative"
            else:
                value = round(float(values[period]), 2)
                months = period_info.at[period, "months"]
                if d.profit_over_balance and months < 12:
                    note = f"Based on {months} months of profit; not annualised"

            results.append(MetricResult(
                id=f"{d.key}@{period}", key=d.key, label=d.label, period=period,
                value=value, unit=d.unit, status=status, formula=d.formula, note=note,
            ))
    return results


def _growth(
    table: pd.DataFrame,
    period_info: pd.DataFrame,
    definitions: list[GrowthDefinition],
) -> list[MetricResult]:
    # groupby splits the periods into same-length groups ("interim-9",
    # "annual-12", ...). shift(1) and diff() then work inside each group, so
    # each period is only ever compared with the previous same-length period.
    groups = period_info["group"]
    days_since_previous = period_info["period_end"].groupby(groups).diff().dt.days
    has_previous = groups.groupby(groups).cumcount() > 0  # False for the first in a group

    results = []
    for d in definitions:
        current = table[d.field]
        previous = current.groupby(groups).shift(1)
        growth = (current - previous) / previous * 100

        for period in table.index:
            value, status, note = None, "calculated", None

            if not has_previous[period]:
                status, note = "missing_data", "No earlier comparable period"
            elif pd.isna(current[period]) or pd.isna(previous[period]):
                status, note = "missing_data", f"Missing {d.field} for this or the previous period"
            elif days_since_previous[period] not in CONSECUTIVE_YEAR_DAYS:
                status, note = "not_meaningful", "Comparable period is not one year earlier"
            elif previous[period] <= 0:
                status = "not_meaningful"
                note = f"Previous {d.field} is zero or negative, so % growth is misleading"
            else:
                value = round(float(growth[period]), 2)

            results.append(MetricResult(
                id=f"{d.key}@{period}", key=d.key, label=d.label, period=period,
                value=value, unit="percent", status=status,
                formula=f"({d.field} − same period a year earlier) ÷ year earlier × 100",
                note=note,
            ))
    return results


def _missing_information(company: Company, table: pd.DataFrame) -> list[str]:
    """Plain-English list of gaps, shown in reports and given to the agents."""
    notes = []
    if not company.periods:
        notes.append("No financial data has been collected for this company yet.")
    elif len(company.periods) < 2:
        notes.append("Only one reporting period is available, so growth cannot be calculated.")

    if company.data_status != "verified":
        notes.append(
            f"Financial data has not been verified against the source "
            f"(status: {company.data_status})."
        )
    if not company.overview.strip():
        notes.append("Company overview has not been written.")

    for p in company.periods:
        if p.period_type == "interim":
            notes.append(
                f"{p.label} covers {p.months} months only; ROE and ROA for it "
                f"are not annualised."
            )
        if p.source.audited is False:
            notes.append(f"{p.label} figures are unaudited.")

    labels = fields_for(company.industry_type)
    for period in table.index:
        missing = [labels[name].label for name in table.columns
                   if pd.isna(table.at[period, name])]
        if missing:
            notes.append(f"{period}: missing {', '.join(missing)}.")
    return notes
