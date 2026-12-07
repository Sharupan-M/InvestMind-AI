"""
Loads company data from datasets/companies/<TICKER>.json.

This is the only module that knows the data lives in JSON files. If an
official data provider is added later, only this file has to change.
"""

import json
import re
from pathlib import Path

from pydantic import ValidationError

from app.config import settings
from app.schemas.company import Company

TICKER_PATTERN = re.compile(r"^[A-Z]{2,6}$")


class CompanyNotFoundError(Exception):
    """No data file exists for the requested ticker."""


class CompanyDataError(Exception):
    """A data file exists but is broken (bad JSON or fails validation)."""


def load_company_file(path: Path) -> Company:
    """Read one JSON file and validate it into a Company."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise CompanyDataError(
            f"{path.name}: invalid JSON on line {error.lineno}: {error.msg}"
        ) from error

    try:
        company = Company.model_validate(raw)
    except ValidationError as error:
        raise CompanyDataError(f"{path.name}: {error}") from error

    if company.ticker != path.stem:
        raise CompanyDataError(
            f"{path.name}: file name must match the ticker '{company.ticker}'"
        )
    return company


def list_companies(data_dir: Path | None = None) -> list[Company]:
    """Load every company, sorted by ticker."""
    data_dir = data_dir or settings.companies_dir
    return [load_company_file(path) for path in sorted(data_dir.glob("*.json"))]


def get_company(ticker: str, data_dir: Path | None = None) -> Company:
    """Load one company by ticker, e.g. get_company("dial")."""
    data_dir = data_dir or settings.companies_dir
    ticker = ticker.strip().upper()

    # Checking the format first also blocks inputs like "../secret", which
    # would otherwise let a request read files outside the data folder.
    if not TICKER_PATTERN.match(ticker):
        raise CompanyNotFoundError(f"'{ticker}' is not a valid ticker")

    path = data_dir / f"{ticker}.json"
    if not path.is_file():
        raise CompanyNotFoundError(f"No data for ticker '{ticker}'")
    return load_company_file(path)
