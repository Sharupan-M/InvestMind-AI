"""
The financial figures we collect for each company, by industry type.

This is the single list of allowed figure names. The company data files,
the validation and the ratio calculations all use it, so a figure name only
has to be defined once.

Standard companies (DIAL, CARG, JKH, HAYL) and banks (COMB) report
differently, so each has its own list.
"""

from dataclasses import dataclass
from typing import Literal

# How a number should be read:
#   "lkr"           -> an amount in the company's unit (e.g. LKR millions)
#   "lkr_per_share" -> rupees per share, never scaled (EPS)
#   "percent"       -> already a percentage, e.g. 17.5 means 17.5%
#   "ratio"         -> a plain ratio, e.g. 1.8 means 1.8 times
MetricUnit = Literal["lkr", "lkr_per_share", "percent", "ratio"]


@dataclass(frozen=True)
class FieldDefinition:
    label: str
    description: str  # where to find it in the annual report
    unit: MetricUnit = "lkr"


STANDARD_FIELDS: dict[str, FieldDefinition] = {
    "revenue": FieldDefinition(
        "Revenue",
        "Revenue / turnover from the consolidated income statement.",
    ),
    "net_profit": FieldDefinition(
        "Net profit",
        "Profit for the year attributable to equity holders of the parent.",
    ),
    "total_assets": FieldDefinition(
        "Total assets",
        "Total assets from the consolidated statement of financial position.",
    ),
    "total_liabilities": FieldDefinition(
        "Total liabilities",
        "Total liabilities from the consolidated statement of financial position.",
    ),
    "total_equity": FieldDefinition(
        "Shareholders' equity",
        "Equity attributable to equity holders of the parent "
        "(excludes non-controlling interests).",
    ),
    "current_assets": FieldDefinition(
        "Current assets",
        "Total current assets.",
    ),
    "current_liabilities": FieldDefinition(
        "Current liabilities",
        "Total current liabilities.",
    ),
    "total_borrowings": FieldDefinition(
        "Total borrowings",
        "All interest-bearing debt: loans and borrowings (current plus "
        "non-current), short-term borrowings and bank overdrafts. "
        "Exclude lease liabilities unless the report combines them.",
    ),
    "eps": FieldDefinition(
        "Earnings per share",
        "Basic EPS in rupees, exactly as reported (not scaled).",
        unit="lkr_per_share",
    ),
}

BANK_FIELDS: dict[str, FieldDefinition] = {
    "net_interest_income": FieldDefinition(
        "Net interest income",
        "Interest income minus interest expense (income statement).",
    ),
    "total_operating_income": FieldDefinition(
        "Total operating income",
        "Total operating income (net interest income + fees + other income).",
    ),
    "operating_expenses": FieldDefinition(
        "Operating expenses",
        "Total operating expenses, before impairment charges and taxes.",
    ),
    "net_profit": FieldDefinition(
        "Net profit",
        "Profit for the year attributable to equity holders of the parent.",
    ),
    "total_assets": FieldDefinition(
        "Total assets",
        "Total assets from the statement of financial position.",
    ),
    "total_liabilities": FieldDefinition(
        "Total liabilities",
        "Total liabilities from the statement of financial position.",
    ),
    "total_equity": FieldDefinition(
        "Shareholders' equity",
        "Equity attributable to equity holders of the parent.",
    ),
    "gross_loans": FieldDefinition(
        "Gross loans and advances",
        "Gross loans and advances to customers, before impairment.",
    ),
    "customer_deposits": FieldDefinition(
        "Customer deposits",
        "Due to depositors / deposits from customers.",
    ),
    "total_capital_ratio": FieldDefinition(
        "Total capital ratio",
        "Total capital adequacy ratio in %, as reported by the bank "
        "(a regulatory figure, so it is taken as reported, not calculated).",
        unit="percent",
    ),
    "eps": FieldDefinition(
        "Earnings per share",
        "Basic EPS in rupees, exactly as reported (not scaled).",
        unit="lkr_per_share",
    ),
}


def fields_for(industry_type: str) -> dict[str, FieldDefinition]:
    """Return the allowed figures for 'standard' or 'bank' companies."""
    return BANK_FIELDS if industry_type == "bank" else STANDARD_FIELDS
