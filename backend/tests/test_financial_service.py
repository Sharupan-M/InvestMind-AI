"""
Tests for the ratio calculations. Expected values are worked out by hand
from the fixtures in conftest.py.
"""

from datetime import date

from app.services.financial_service import calculate_metrics
from tests.conftest import make_company, make_period


def value(analysis, metric_id):
    return analysis.get_metric(metric_id).value


def status(analysis, metric_id):
    return analysis.get_metric(metric_id).status


# --- Standard companies -----------------------------------------------------

def test_standard_ratios(standard_company):
    a = calculate_metrics(standard_company)

    assert value(a, "net_profit_margin@FY2024/25") == 12.5   # 150 / 1200 × 100
    assert value(a, "roe@FY2024/25") == 25.0                  # 150 / 600 × 100
    assert value(a, "roa@FY2023/24") == 5.0                   # 100 / 2000 × 100
    assert value(a, "debt_to_equity@FY2023/24") == 0.5        # 250 / 500
    assert value(a, "current_ratio@FY2023/24") == 2.0         # 600 / 300
    assert value(a, "current_ratio@FY2024/25") == 1.5         # 660 / 440


def test_standard_growth(standard_company):
    a = calculate_metrics(standard_company)

    assert value(a, "revenue_growth@FY2024/25") == 20.0       # 1000 → 1200
    assert value(a, "net_profit_growth@FY2024/25") == 50.0    # 100 → 150
    assert value(a, "eps_growth@FY2024/25") == 50.0           # 2.0 → 3.0


def test_first_period_has_no_growth(standard_company):
    a = calculate_metrics(standard_company)
    assert status(a, "revenue_growth@FY2023/24") == "missing_data"


def test_reported_figures_are_citable(standard_company):
    a = calculate_metrics(standard_company)
    revenue = a.get_metric("revenue@FY2024/25")
    assert revenue.value == 1200
    assert revenue.status == "reported"
    assert a.get_metric("eps@FY2024/25").unit == "lkr_per_share"


def test_metric_ids_are_unique(standard_company):
    ids = [m.id for m in calculate_metrics(standard_company).metrics]
    assert len(ids) == len(set(ids))


def test_periods_are_sorted_oldest_first():
    company = make_company([
        make_period("FY2024/25", date(2025, 3, 31), revenue=1200),
        make_period("FY2023/24", date(2024, 3, 31), revenue=1000),
    ])
    a = calculate_metrics(company)
    assert [p.label for p in a.periods] == ["FY2023/24", "FY2024/25"]
    assert value(a, "revenue_growth@FY2024/25") == 20.0


# --- Missing and unusual data ------------------------------------------------

def test_missing_figure_is_explained_not_guessed():
    company = make_company([
        make_period("FY2024/25", date(2025, 3, 31), net_profit=100, total_equity=None),
    ])
    a = calculate_metrics(company)
    roe = a.get_metric("roe@FY2024/25")

    assert roe.value is None
    assert roe.status == "missing_data"
    assert "total_equity" in roe.note
    assert any("Shareholders' equity" in note for note in a.missing_information)


def test_negative_equity_makes_roe_not_meaningful():
    company = make_company([
        make_period("FY2024/25", date(2025, 3, 31), net_profit=100, total_equity=-50),
    ])
    assert status(calculate_metrics(company), "roe@FY2024/25") == "not_meaningful"


def test_growth_from_a_loss_is_not_meaningful():
    company = make_company([
        make_period("FY2023/24", date(2024, 3, 31), net_profit=-100),
        make_period("FY2024/25", date(2025, 3, 31), net_profit=50),
    ])
    assert status(calculate_metrics(company), "net_profit_growth@FY2024/25") == "not_meaningful"


def test_growth_across_a_gap_year_is_not_meaningful():
    company = make_company([
        make_period("FY2022/23", date(2023, 3, 31), revenue=1000),
        make_period("FY2024/25", date(2025, 3, 31), revenue=1200),
    ])
    assert status(calculate_metrics(company), "revenue_growth@FY2024/25") == "not_meaningful"


def test_company_without_data():
    company = make_company([], data_status="template", overview="")
    a = calculate_metrics(company)

    assert a.metrics == []
    assert any("No financial data" in note for note in a.missing_information)
    assert any("overview" in note for note in a.missing_information)


def test_unverified_data_is_flagged(standard_company):
    draft = standard_company.model_copy(update={"data_status": "draft"})
    assert any("not been verified" in n for n in calculate_metrics(draft).missing_information)


# --- Banks -------------------------------------------------------------------

def test_bank_ratios(bank_company):
    a = calculate_metrics(bank_company)

    assert value(a, "cost_to_income@FY2023") == 40.0          # 320 / 800 × 100
    assert value(a, "loans_to_deposits@FY2023") == 80.0       # 6000 / 7500 × 100
    assert value(a, "equity_to_assets@FY2023") == 10.0        # 1000 / 10000 × 100
    assert value(a, "roe@FY2024") == 20.0                     # 250 / 1250 × 100
    assert value(a, "net_interest_income_growth@FY2024") == 10.0
    assert value(a, "loan_growth@FY2024") == 10.0


def test_bank_capital_ratio_is_reported_not_calculated(bank_company):
    ratio = calculate_metrics(bank_company).get_metric("total_capital_ratio@FY2024")
    assert ratio.value == 18.0
    assert ratio.status == "reported"


def test_bank_has_no_standard_only_ratios(bank_company):
    a = calculate_metrics(bank_company)
    assert a.get_metric("current_ratio@FY2024") is None
    assert a.get_metric("debt_to_equity@FY2024") is None
