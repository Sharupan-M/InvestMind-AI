"""
Citation checking: Python's guard against invented numbers.

The agents may only argue from metrics that Python calculated. After
Gemini answers, every point goes through `check_case()`:

  - it must cite at least one metric id;
  - every cited id must exist in the FinancialAnalysis;
  - every cited metric must have a value (not missing_data / not_meaningful);
  - any number written in the claim must match one of the cited values
    (rounding and unit scaling allowed, e.g. 31.07 -> "31.1").

A point that fails any rule is rejected as a whole, with the reasons.
"""

import re

from app.schemas.agents import AnalystCase, CitedPoint, RejectedPoint
from app.schemas.financial import FinancialAnalysis, MetricResult

# A number such as 12, 12.5, 1,234,567 or 0.43 (also catches "-3.2").
NUMBER_PATTERN = re.compile(r"-?\d+(?:,\d{3})*(?:\.\d+)?")

# Writing 28,543,426 (thousands) as "28.5 million" or "28.5 billion" is a
# fair way to say the same number, so values are also compared after these
# scalings.
SCALES = (1, 1e-3, 1e-6, 1e-9)

# How close a written number must be to a real value: 1% or one unit of
# the last written digit, whichever is larger.
RELATIVE_TOLERANCE = 0.01


def check_case(
    case: AnalystCase, analysis: FinancialAnalysis
) -> tuple[list[CitedPoint], list[RejectedPoint]]:
    """Split Gemini's points into accepted and rejected ones."""
    accepted: list[CitedPoint] = []
    rejected: list[RejectedPoint] = []

    for point in case.points:
        # The headline is checked too: a short bullet must not slip in a
        # figure that the cited metrics do not support.
        text = f"{point.headline} {point.claim}"
        evidence, reasons = check_claim(text, point.evidence_ids, analysis)
        if reasons:
            rejected.append(RejectedPoint(
                headline=point.headline, claim=point.claim,
                evidence_ids=point.evidence_ids, reasons=reasons,
            ))
        else:
            accepted.append(CitedPoint(headline=point.headline, claim=point.claim,
                                       evidence=evidence))

    return accepted, rejected


def unsupported_numbers(text: str, metrics: list[MetricResult],
                        period_labels: list[str]) -> list[str]:
    """Numbers in `text` that do not match any of the given metric values.

    Period labels ("9M Sep 2026", "FY2024/25") are removed first, so their
    digits are not mistaken for figures. Small whole numbers (1-12), as in
    "9 months" or "3 periods", are allowed.
    """
    for label in sorted(period_labels, key=len, reverse=True):
        text = text.replace(label, " ")

    values = [m.value for m in metrics if m.value is not None]
    unmatched = []
    for written in NUMBER_PATTERN.findall(text):
        number = float(written.replace(",", ""))
        if number.is_integer() and 1 <= number <= 12:
            continue
        if not any(_matches(written, number, value) for value in values):
            unmatched.append(written)
    return unmatched


def check_claim(claim: str, evidence_ids: list[str], analysis: FinancialAnalysis
                ) -> tuple[list[MetricResult], list[str]]:
    """Check one claim. Returns (cited metrics, reasons it failed).
    The claim passes when the list of reasons is empty."""
    reasons: list[str] = []
    evidence: list[MetricResult] = []

    if not evidence_ids:
        reasons.append("No evidence cited.")

    # dict.fromkeys removes duplicate ids but keeps their order.
    for metric_id in dict.fromkeys(evidence_ids):
        metric = analysis.get_metric(metric_id)
        if metric is None:
            reasons.append(f"'{metric_id}' is not a known metric.")
        elif metric.value is None:
            reasons.append(f"'{metric_id}' has no value ({metric.status}).")
        else:
            evidence.append(metric)

    if not reasons:
        period_labels = [p.label for p in analysis.periods]
        for written in unsupported_numbers(claim, evidence, period_labels):
            reasons.append(f"The figure '{written}' does not match any cited metric.")

    return evidence, reasons


def _matches(written: str, number: float, value: float) -> bool:
    decimals = len(written.split(".")[1]) if "." in written else 0
    rounding_step = 10 ** -decimals  # "31.1" may stand for 31.05 to 31.15
    for scale in SCALES:
        scaled = abs(value) * scale
        tolerance = max(RELATIVE_TOLERANCE * scaled, rounding_step / 2)
        # abs(): "fell by 3.2%" may describe a growth value of -3.2.
        if abs(abs(number) - scaled) <= tolerance:
            return True
    return False
