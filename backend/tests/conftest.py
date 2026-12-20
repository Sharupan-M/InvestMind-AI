"""
Shared test helpers. Pytest loads this file automatically.

The numbers here are made up and chosen so results are easy to check by
hand. They are test data only, never real company figures.
"""

from datetime import date

import pytest

from app.schemas.company import Company

TEST_SOURCE = {"document": "Test fixture (not real data)", "collected_date": "2026-12-07"}


def make_period(label: str, period_end: date, *, period_type: str = "annual",
                months: int = 12, audited: bool | None = None, **figures) -> dict:
    return {"label": label, "period_end": period_end, "period_type": period_type,
            "months": months, "source": {**TEST_SOURCE, "audited": audited},
            "figures": figures}


def make_company(periods: list[dict], industry_type: str = "standard", **overrides) -> Company:
    data = {
        "ticker": "TESTCO",
        "cse_symbol": "TESTCO.N0000",
        "name": "Test Company PLC",
        "sector": "Testing",
        "industry_type": industry_type,
        "overview": "A fictional company used in tests.",
        "unit": "LKR millions",
        "data_status": "verified",
        "periods": periods,
    }
    data.update(overrides)
    return Company.model_validate(data)


@pytest.fixture
def standard_company() -> Company:
    """Two consecutive years with round numbers."""
    return make_company([
        make_period("FY2023/24", date(2024, 3, 31),
                    revenue=1000, net_profit=100, total_assets=2000,
                    total_liabilities=1500, total_equity=500, current_assets=600,
                    current_liabilities=300, total_borrowings=250, eps=2.0),
        make_period("FY2024/25", date(2025, 3, 31),
                    revenue=1200, net_profit=150, total_assets=2400,
                    total_liabilities=1800, total_equity=600, current_assets=660,
                    current_liabilities=440, total_borrowings=300, eps=3.0),
    ])


@pytest.fixture
def bank_company() -> Company:
    return make_company([
        make_period("FY2023", date(2023, 12, 31),
                    net_interest_income=500, total_operating_income=800,
                    operating_expenses=320, net_profit=200, total_assets=10000,
                    total_liabilities=9000, total_equity=1000, gross_loans=6000,
                    customer_deposits=7500, total_capital_ratio=17.5, eps=10.0),
        make_period("FY2024", date(2024, 12, 31),
                    net_interest_income=550, total_operating_income=900,
                    operating_expenses=360, net_profit=250, total_assets=11000,
                    total_liabilities=9750, total_equity=1250, gross_loans=6600,
                    customer_deposits=8000, total_capital_ratio=18.0, eps=12.5),
    ], industry_type="bank")


@pytest.fixture
def db():
    """A fresh, empty database in memory for each test."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool

    from app.database import Base
    from app.models import market_brief, research_run  # noqa: F401  (registers the tables)

    # StaticPool: every session shares the one in-memory database.
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False},
                           poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()


@pytest.fixture
def research_report(standard_company):
    """A complete ResearchReport built without any AI call."""
    from app.agents.judge import run_judge
    from app.schemas.agents import AnalystReport
    from app.schemas.research import ResearchReport
    from app.services.financial_service import calculate_metrics

    analysis = calculate_metrics(standard_company)
    bull, bear = (AnalystReport(role=role, ticker="TESTCO", summary=f"{role} case",
                                points=[], rejected_points=[], caveats=[])
                  for role in ("bull", "bear"))
    # With no points on either side, Python decides "insufficient_evidence".
    judge = run_judge(analysis, bull, bear, llm=None)
    return ResearchReport(analysis=analysis, bull=bull, bear=bear, judge=judge)
