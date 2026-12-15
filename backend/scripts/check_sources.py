"""
Check every figure in the company data files against the source PDFs.

For each number it reports whether it is printed on the page the data file
names (found), on another page (found elsewhere: check the page number),
not printed but explained in the period's notes (e.g. two lines added up),
or not found at all (check it by hand).

macOS only: PDF text is read with scripts/pdf_text.swift (built-in PDFKit).
The PDFs are not part of the project; point the script at your folder.

Run from the backend/ folder:
    python -m scripts.check_sources                  # all companies
    python -m scripts.check_sources DIAL COMB
    python -m scripts.check_sources --reports-dir ~/Downloads/cse-reports
"""

import argparse
import subprocess
import sys
from functools import cache
from pathlib import Path

from app.services.company_service import get_company, list_companies
from app.services.source_check import check_period, source_file_name, split_pages

SWIFT_SCRIPT = Path(__file__).with_name("pdf_text.swift")

LABELS = {
    "found": "ok",
    "found_elsewhere": "OTHER PAGE",
    "explained_in_notes": "see notes",
    "not_found": "NOT FOUND",
}


@cache
def pdf_pages(path: Path) -> dict[int, str]:
    output = subprocess.run(
        ["swift", str(SWIFT_SCRIPT), str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return split_pages(output)


def find_pdf(reports_dir: Path, name: str) -> Path | None:
    return next(reports_dir.rglob(name), None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tickers", nargs="*", help="default: every company")
    parser.add_argument("--reports-dir", type=Path,
                        default=Path.home() / "Downloads" / "cse-reports")
    args = parser.parse_args()

    if not args.reports_dir.is_dir():
        sys.exit(f"Reports folder not found: {args.reports_dir}")

    companies = ([get_company(t) for t in args.tickers] if args.tickers
                 else list_companies())
    problems = 0
    for company in companies:
        print(f"\n{company.ticker} - {company.name} (status: {company.data_status})")
        for period in company.periods:
            name = source_file_name(period)
            pdf = find_pdf(args.reports_dir, name) if name else None
            if pdf is None:
                print(f"  {period.label}: source PDF {name or '(no file name)'} not found, skipped")
                problems += 1
                continue
            for check in check_period(period, pdf_pages(pdf)):
                pages = ", ".join(map(str, check.pages)) or "-"
                print(f"  {check.period:<12} {check.figure:<24} {check.value:>18,.2f}"
                      f"  {LABELS[check.outcome]:<10}  pages {pages}")
                problems += check.outcome in ("found_elsewhere", "not_found")

    print(f"\n{problems} item(s) to check by hand." if problems
          else "\nEvery figure was found in its source.")


if __name__ == "__main__":
    main()
