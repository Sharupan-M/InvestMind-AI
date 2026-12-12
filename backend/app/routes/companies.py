"""
API endpoints for companies.

Each endpoint is a thin layer: it calls a service and returns the result.
The services raise CompanyNotFoundError / CompanyDataError, which
app/errors.py turns into proper HTTP responses (404 / 500), so the
endpoints do not need try/except blocks.
"""

from fastapi import APIRouter

from app.schemas.company import Company, CompanySummary
from app.schemas.financial import FinancialAnalysis
from app.services.company_service import get_company, list_companies
from app.services.financial_service import calculate_metrics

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
