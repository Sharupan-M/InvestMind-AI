"""
The Bull Analyst and the Bear Analyst.

Both agents see exactly the same data: the metrics Python calculated for
one company. They differ only in their role:
    Bull -> the strongest honest case FOR the company's financial position
    Bear -> the strongest honest case AGAINST it (weaknesses and risks)

Flow of run_analyst():
1. If no metric has a value, return an empty report without calling Gemini.
2. Build the prompt: company details, periods, every metric with its id.
3. Ask Gemini for an AnalystCase (structured JSON).
4. Check every citation in Python (app/agents/evidence.py).
5. Return an AnalystReport with accepted and rejected points.
"""

from app.agents.evidence import check_case, numbers_in, unsupported_numbers
from app.agents.news import describe_news
from app.agents.llm_client import GeminiClient
from app.schemas.agents import AnalystCase, AnalystReport, AnalystRole
from app.schemas.financial import FinancialAnalysis, MetricResult
from app.schemas.news import NewsItem

SHARED_RULES = """\
You analyse companies listed on the Colombo Stock Exchange (CSE) in Sri Lanka.

Rules you must follow:
1. Use ONLY the data in the message: the METRICS and, if given, the NEWS.
   Do not use outside knowledge about the company, its share price,
   management or the economy.
2. Every point must cite evidence: metric ids copied exactly from the
   METRICS list (only metrics that have a value) and/or news ids from the
   NEWS list (e.g. news:2). Prefer the figures; use news for context, such
   as a reason behind a change in the figures or an event the figures do
   not show yet. News is media reporting, not audited data.
3. Do not write figures in your text. Describe direction and size in words
   ("rose sharply", "below one", "roughly doubled"). The app shows the exact
   cited values next to each point. Period labels may be used.
4. Compare like with like. Interim periods (e.g. 9 months) are compared only
   with the same months of the previous year. ROE and ROA for interim periods
   are not annualised: do not compare them with full-year figures or with
   typical annual returns.
5. Never give a buy, sell or hold recommendation, a price target or a share
   price prediction: that is left to the Judge's outlook. You may discuss
   valuation (e.g. the share trading below book value) using the valuation
   items in the NEWS list, citing them.
6. If the data is unverified, unaudited, interim or incomplete, say so in
   caveats.
7. Give at most five points, strongest first. If the data offers little
   support for your side, give fewer points and say so in the summary.
   Never stretch the evidence to fill the list.
8. Write for a busy reader. Each point has a headline of at most 12 words
   that makes sense on its own, like a bullet in a briefing note; the
   explanation goes in the detail. Keep the summary to one sentence.
"""

ROLE_INSTRUCTIONS: dict[AnalystRole, str] = {
    "bull": """\
You are the Bull Analyst. Build the strongest honest case that the company's
financial position and performance are sound: growth, profitability,
efficiency and balance-sheet strength shown in the data. Stay factual: a
strong case is one a sceptical reader cannot dismiss.
""",
    "bear": """\
You are the Bear Analyst. Build the strongest honest case that the company's
financial position and performance carry weaknesses or risks: slowing or
negative growth, thin or falling margins, high leverage, weak liquidity, or
anything that looks less solid than it first appears. Stay factual: point out
real weaknesses in the data, not imagined ones.
""",
}


def run_bull_analyst(analysis: FinancialAnalysis, llm: GeminiClient | None = None,
                     news: list[NewsItem] = ()) -> AnalystReport:
    return run_analyst("bull", analysis, llm, news)


def run_bear_analyst(analysis: FinancialAnalysis, llm: GeminiClient | None = None,
                     news: list[NewsItem] = ()) -> AnalystReport:
    return run_analyst("bear", analysis, llm, news)


def run_analyst(role: AnalystRole, analysis: FinancialAnalysis,
                llm: GeminiClient | None = None,
                news: list[NewsItem] = ()) -> AnalystReport:
    """Run one analyst. `llm` lets tests pass a fake instead of Gemini."""
    if not any(m.value is not None for m in analysis.metrics):
        return AnalystReport(
            role=role, ticker=analysis.ticker,
            summary="Not enough data to build a case: no metric has a value.",
            points=[], rejected_points=[],
            caveats=analysis.missing_information,
        )

    llm = llm or GeminiClient()
    case = llm.generate_structured(
        system_instruction=SHARED_RULES + "\n" + ROLE_INSTRUCTIONS[role],
        prompt=build_prompt(analysis, news),
        response_model=AnalystCase,
    )

    accepted, rejected = check_case(case, analysis, news)
    return AnalystReport(
        role=role,
        ticker=analysis.ticker,
        summary=case.summary,
        points=accepted,
        rejected_points=rejected,
        caveats=case.caveats,
        warnings=_text_warnings(case, analysis, news),
        model_used=llm.last_model_used,
    )


def build_prompt(analysis: FinancialAnalysis, news: list[NewsItem] = ()) -> str:
    """The analysts' prompt: the data, the news, then the task."""
    return (describe_analysis(analysis) + "\n\n" + describe_news(list(news))
            + "\n\nWrite your case following your rules.")


def describe_analysis(analysis: FinancialAnalysis) -> str:
    """Turn the FinancialAnalysis into plain text for Gemini. The Judge uses
    this too, so all three agents see exactly the same data."""
    lines = [
        f"COMPANY: {analysis.company_name} ({analysis.ticker})",
        f"Industry type: {analysis.industry_type}",
        f"Amounts are in {analysis.amount_unit}.",
        f"Data status: {analysis.data_status}",
        "",
        "PERIODS (oldest first):",
    ]
    audited = {True: "audited", False: "unaudited", None: "audit status unknown"}
    for p in analysis.periods:
        lines.append(
            f"- {p.label}: {p.months} months ended {p.period_end}, "
            f"{p.period_type}, {audited[p.source.audited]}"
        )

    lines += ["", "METRICS (id | name | value | note):"]
    for m in analysis.metrics:
        note = f" | {m.note}" if m.note else ""
        lines.append(f"- {m.id} | {m.label} | {format_value(m)}{note}")

    lines += ["", "KNOWN GAPS AND LIMITATIONS:"]
    lines += [f"- {item}" for item in analysis.missing_information] or ["- None"]
    return "\n".join(lines)


def format_value(metric: MetricResult) -> str:
    if metric.value is None:
        return f"no value ({metric.status}), do not cite"
    if metric.unit == "percent":
        return f"{metric.value:,.2f}%"
    if metric.unit == "ratio":
        return f"{metric.value:,.2f}x"
    if metric.unit == "lkr_per_share":
        return f"LKR {metric.value:,.2f} per share"
    return f"{metric.value:,.0f}"  # amounts, in the unit stated at the top


def _text_warnings(case: AnalystCase, analysis: FinancialAnalysis,
                   news: list[NewsItem] = ()) -> list[str]:
    """Flag figures in the summary or caveats that match no metric or news item."""
    labels = [p.label for p in analysis.periods]
    news_numbers = [n for item in news for n in numbers_in(item.text)]
    warnings = []
    for part, text in [("summary", case.summary),
                       *[("caveat", caveat) for caveat in case.caveats]]:
        for written in unsupported_numbers(text, analysis.metrics, labels, news_numbers):
            warnings.append(f"The {part} mentions '{written}', "
                            "which matches no calculated metric.")
    return warnings
