"""
Run the full research workflow for one company: Bull, Bear, then Judge.
This makes three real Gemini calls.

Run from the backend/ folder:
    python -m scripts.run_research DIAL
"""

import sys

from app.agents.analysts import format_value
from app.agents.llm_client import LLMError
from app.schemas.agents import JudgeReport
from app.services.company_service import CompanyDataError, CompanyNotFoundError
from app.workflows.research import run_research
from scripts.run_agents import print_report

VERDICT_TEXT = {
    "bull_case_stronger": "The data supports the Bull case more strongly",
    "bear_case_stronger": "The data supports the Bear case more strongly",
    "balanced": "Both cases are about equally supported",
    "insufficient_evidence": "Insufficient evidence to judge",
}


def print_judge(report: JudgeReport) -> None:
    print(f"\n=== JUDGE (model: {report.model_used}) ===")
    print(f"\nVerdict:    {VERDICT_TEXT[report.verdict]}")
    print(f"Confidence: {report.confidence}. {report.confidence_explanation}")
    for note in report.confidence_adjustments:
        print(f"  (adjusted by Python) {note}")

    print(f"\n{report.summary}")
    for takeaway in report.takeaways:
        print(f"  - {takeaway}")
    print(f"\nBull case: {report.bull_assessment}")
    print(f"Bear case: {report.bear_assessment}")

    if report.key_findings:
        print("\nKey findings:")
        for number, finding in enumerate(report.key_findings, start=1):
            print(f"{number}. [{finding.favours}] {finding.headline}\n   {finding.finding}")
            for metric in finding.evidence:
                print(f"     - {metric.label}, {metric.period}: {format_value(metric)}")

    if report.rejected_findings:
        print("\nRejected by the citation check:")
        for finding in report.rejected_findings:
            print(f"  x {finding.claim}: {' '.join(finding.reasons)}")

    if report.open_questions:
        print("\nOpen questions:")
        for question in report.open_questions:
            print(f"  - {question}")

    for warning in report.warnings:
        print(f"\nWARNING: {warning}")

    print("\nThis is research, not investment advice.")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m scripts.run_research <TICKER>")

    print("Running Bull, Bear and Judge (three Gemini calls)...")
    try:
        result = run_research(sys.argv[1])
    except (CompanyNotFoundError, CompanyDataError) as error:
        sys.exit(f"Error: {error}")
    except LLMError as error:
        sys.exit(f"Gemini error: {error}")

    a = result.analysis
    print(f"\n{a.company_name} ({a.ticker}), data status: {a.data_status}")
    print_report(result.bull)
    print_report(result.bear)
    print_judge(result.judge)


if __name__ == "__main__":
    main()
