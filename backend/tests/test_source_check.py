from datetime import date

from app.schemas.company import FinancialPeriod
from app.services.source_check import (
    check_period,
    number_spellings,
    pages_containing,
    source_file_name,
    split_pages,
    stated_pages,
)


def make_source_period(pages: str | None = "4", notes: str | None = None,
                       document: str = "Interim report (file 389_176.pdf)",
                       **figures) -> FinancialPeriod:
    return FinancialPeriod.model_validate({
        "label": "9M Sep 2025", "period_end": date(2025, 9, 30),
        "period_type": "interim", "months": 9,
        "source": {"document": document, "pages": pages, "notes": notes,
                   "collected_date": date(2026, 12, 8)},
        "figures": figures,
    })


def outcomes(period, pages):
    return {c.figure: c.outcome for c in check_period(period, pages)}


# --- reading the data file ---------------------------------------------------

def test_source_file_name_handles_spaces_and_brackets():
    assert source_file_name(make_source_period(document="Report (file 389_176.pdf)")) == "389_176.pdf"
    assert source_file_name(
        make_source_period(document="Report (comparative) (file 457_17 (1).pdf)")
    ) == "457_17 (1).pdf"
    assert source_file_name(make_source_period(document="Annual Report 2025")) is None


def test_stated_pages_ignores_printed_page_numbers():
    assert stated_pages("3-4 (printed pages 2-3)") == {3, 4}
    assert stated_pages("6, 10-11, 21") == {6, 10, 11, 21}
    assert stated_pages("9 and 11 (printed pages 7 and 9)") == {9, 11}
    assert stated_pages(None) == set()


def test_split_pages():
    text = "=== PAGE 1 ===\ncover\n=== PAGE 2 ===\nRevenue 1,234\n"
    assert split_pages(text) == {1: "\ncover\n", 2: "\nRevenue 1,234\n"}


# --- matching numbers ---------------------------------------------------------

def test_number_spellings():
    assert number_spellings(125375175) == ["125,375,175"]
    assert number_spellings(-5000) == ["5,000"]
    assert number_spellings(0.66) == ["0.66", "0.660"]
    assert number_spellings(16.79) == ["16.79", "16.790"]


def test_number_must_match_whole():
    pages = {1: "Revenue 11,234 and 1,234.56", 2: "Net profit (1,234)", 3: "16.790%"}
    assert pages_containing(1234, pages) == [2]
    assert pages_containing(-1234, pages) == [2]
    assert pages_containing(16.79, pages) == [3]


# --- outcomes -----------------------------------------------------------------

def test_figure_on_the_stated_page_is_found():
    period = make_source_period(pages="4", revenue=1_234_567)
    assert outcomes(period, {4: "Revenue 1,234,567"}) == {"revenue": "found"}


def test_figure_on_another_page_is_flagged():
    period = make_source_period(pages="6", revenue=1_234_567)
    result = check_period(period, {5: "Revenue 1,234,567"})
    assert result[0].outcome == "found_elsewhere"
    assert result[0].pages == [5]


def test_missing_figure_is_not_found():
    period = make_source_period(revenue=7_777_777)
    assert outcomes(period, {4: "Revenue 1,234,567"}) == {"revenue": "not_found"}


def test_figure_added_up_in_notes_is_explained():
    period = make_source_period(
        notes="total_borrowings = non-current 100 + current 200.",
        total_borrowings=300,
    )
    assert outcomes(period, {4: "nothing here"}) == {"total_borrowings": "explained_in_notes"}


def test_restated_value_quoted_in_notes_is_explained():
    period = make_source_period(
        notes="Total operating income was restated to 140,186,354.",
        total_operating_income=140_186_354,
    )
    assert outcomes(period, {4: "Total operating income 140,498,070"}) == {
        "total_operating_income": "explained_in_notes"
    }


def test_empty_figures_are_skipped():
    period = make_source_period(revenue=None, net_profit=5)
    assert list(outcomes(period, {4: "Net profit 5.00"})) == ["net_profit"]
