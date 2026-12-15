"""
Check the figures in a company's data file against the text of its source
reports: is each number actually printed in the document, and on the page the
data file says?

This is a data-entry aid, not proof. A number can appear by coincidence on
the right page, and a figure that was added up from two lines (explained in
the period's notes) will not appear at all. The person still decides whether
the data is "verified"; this only shows where to look.

The PDF text itself comes from scripts/check_sources.py; everything here works
on plain text, so it can be tested without PDF files.
"""

import re
from dataclasses import dataclass
from typing import Literal

from app.schemas.company import FinancialPeriod

# "file 389_1763080415996.pdf" inside the source document description.
# File names may contain spaces and brackets, e.g. "457_176 (1).pdf".
_FILE_PATTERN = re.compile(r"file (\S.*?\.pdf)", re.IGNORECASE)

Outcome = Literal["found", "found_elsewhere", "explained_in_notes", "not_found"]


@dataclass
class FigureCheck:
    period: str
    figure: str
    value: float
    outcome: Outcome
    pages: list[int]  # every PDF page the number was found on


def source_file_name(period: FinancialPeriod) -> str | None:
    """The PDF file name mentioned in the period's source, if any."""
    match = _FILE_PATTERN.search(period.source.document)
    return match.group(1).strip() if match else None


def stated_pages(pages: str | None) -> set[int]:
    """PDF page numbers from the "pages" field.

    "3-4 (printed pages 2-3)" -> {3, 4}; "6, 10-11, 21" -> {6, 10, 11, 21}.
    Text in brackets describes printed page numbers and is ignored.
    """
    if not pages:
        return set()
    result: set[int] = set()
    for start, end in re.findall(r"(\d+)(?:\s*-\s*(\d+))?", re.sub(r"\(.*?\)", "", pages)):
        result.update(range(int(start), int(end or start) + 1))
    return result


def number_spellings(value: float) -> list[str]:
    """The ways a value is likely printed in a report.

    125375175 -> "125,375,175"; 0.66 -> "0.66", "0.660";
    22.6 -> "22.6", "22.60", "22.600" (capital ratios are often printed
    with three decimals).
    Negative numbers are searched without the sign, because reports print
    them as (1,234) or -1,234.
    """
    value = abs(value)
    if value == int(value):
        whole = int(value)
        spellings = [f"{whole:,}"]
        if whole < 1000:
            spellings.append(f"{whole}.00")
        return spellings
    spellings = [repr(value)]
    for places in (2, 3):
        padded = f"{value:.{places}f}"
        if padded not in spellings and float(padded) == value:
            spellings.append(padded)
    return spellings


def pages_containing(value: float, pages: dict[int, str]) -> list[int]:
    """PDF pages whose text contains the value as a whole number,
    e.g. 1,234 does not match inside 11,234 or 1,234.5."""
    patterns = [
        re.compile(rf"(?<![\d,.]){re.escape(s)}(?![\d]|[,.]\d)")
        for s in number_spellings(value)
    ]
    return sorted(n for n, text in pages.items() if any(p.search(text) for p in patterns))


def explained_in_notes(figure: str, value: float, notes: str) -> bool:
    """The notes describe how this figure was read: they name it
    ("total_equity = ...") or quote its value (e.g. a restated number)."""
    return figure in notes or bool(pages_containing(value, {0: notes}))


def check_period(period: FinancialPeriod, pages: dict[int, str]) -> list[FigureCheck]:
    """Look up every non-empty figure of one period in its report's text.

    Order matters: a figure on the stated page is fine; one the notes explain
    (added up, restated) is fine even if the number also appears elsewhere
    by coincidence; only then is "printed on another page" a warning.
    """
    expected_pages = stated_pages(period.source.pages)
    notes = period.source.notes or ""
    results = []
    for figure, value in period.figures.items():
        if value is None:
            continue
        found_on = pages_containing(value, pages)
        if found_on and (not expected_pages or expected_pages & set(found_on)):
            outcome: Outcome = "found"
        elif explained_in_notes(figure, value, notes):
            outcome = "explained_in_notes"
        elif found_on:
            outcome = "found_elsewhere"
        else:
            outcome = "not_found"
        results.append(FigureCheck(period.label, figure, value, outcome, found_on))
    return results


def split_pages(text: str) -> dict[int, str]:
    """Split pdf_text.swift output ("=== PAGE n ===" markers) into pages."""
    parts = re.split(r"^=== PAGE (\d+) ===$", text, flags=re.MULTILINE)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
