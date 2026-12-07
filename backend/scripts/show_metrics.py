"""
Print a company's calculated metrics as a table, to check your data entry.

Run from the backend/ folder:
    python -m scripts.show_metrics DIAL
"""

import sys

import pandas as pd

from app.services.company_service import (
    CompanyDataError,
    CompanyNotFoundError,
    get_company,
)
from app.services.financial_service import calculate_metrics


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.show_metrics <TICKER>")

    try:
        company = get_company(sys.argv[1])
    except (CompanyNotFoundError, CompanyDataError) as error:
        sys.exit(f"Error: {error}")

    analysis = calculate_metrics(company)
    print(f"\n{analysis.company_name} ({analysis.ticker}), "
          f"amounts in {analysis.amount_unit}, status: {analysis.data_status}\n")

    if analysis.metrics:
        # Show the value if there is one, otherwise the reason it is missing.
        rows = [
            {"metric": m.label, "period": m.period,
             "shown": m.value if m.value is not None else f"({m.status})"}
            for m in analysis.metrics
        ]
        table = pd.DataFrame(rows).pivot(index="metric", columns="period", values="shown")
        print(table[[p.label for p in analysis.periods]].to_string(), "\n")

    print("Missing information:")
    for note in analysis.missing_information or ["None"]:
        print(f"  - {note}")


if __name__ == "__main__":
    main()
