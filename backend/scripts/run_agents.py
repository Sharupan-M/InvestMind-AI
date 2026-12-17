"""
Run the Bull and Bear analysts for one company and print their cases.
This makes real Gemini calls (two per run).

Run from the backend/ folder:
    python -m scripts.run_agents DIAL
"""

import sys

from app.agents.analysts import format_value, run_bear_analyst, run_bull_analyst
from app.agents.llm_client import GeminiClient, LLMError
from app.schemas.agents import AnalystReport
from app.services.company_service import (
    CompanyDataError,
    CompanyNotFoundError,
    get_company,
)
from app.services.financial_service import calculate_metrics


def print_report(report: AnalystReport) -> None:
    title = "BULL ANALYST" if report.role == "bull" else "BEAR ANALYST"
    print(f"\n=== {title} (model: {report.model_used}) ===")
    print(f"\n{report.summary}\n")

    for number, point in enumerate(report.points, start=1):
        print(f"{number}. {point.headline}\n   {point.claim}")
        for metric in point.evidence:
            print(f"     - {metric.label}, {metric.period}: {format_value(metric)}")

    if report.rejected_points:
        print("\nRejected by the citation check:")
        for point in report.rejected_points:
            print(f"  x {point.claim}")
            for reason in point.reasons:
                print(f"      {reason}")

    if report.caveats:
        print("\nCaveats:")
        for caveat in report.caveats:
            print(f"  - {caveat}")

    for warning in report.warnings:
        print(f"\nWARNING: {warning}")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.run_agents <TICKER>")

    try:
        company = get_company(sys.argv[1])
    except (CompanyNotFoundError, CompanyDataError) as error:
        sys.exit(f"Error: {error}")

    analysis = calculate_metrics(company)
    print(f"{analysis.company_name} ({analysis.ticker}), data status: {analysis.data_status}")

    try:
        llm = GeminiClient()
        print("Asking the Bull Analyst...")
        bull = run_bull_analyst(analysis, llm)
        print("Asking the Bear Analyst...")
        bear = run_bear_analyst(analysis, llm)
    except LLMError as error:
        sys.exit(f"Gemini error: {error}")

    print_report(bull)
    print_report(bear)


if __name__ == "__main__":
    main()
