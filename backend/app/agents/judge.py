"""
The Judge: weighs the Bull and Bear cases against the data.

The verdict says which case the data supports better. It is NOT advice to
buy, sell or hold. "insufficient_evidence" is a valid answer and is
preferred over a forced conclusion.

Flow of run_judge():
1. If there is nothing to judge, Python returns "insufficient_evidence"
   itself, without asking Gemini (see judge_rules.py).
2. Build the prompt: the same data the analysts saw, both cases (only the
   points that passed the citation check), and the confidence limit.
3. Ask Gemini for a JudgeDecision.
4. Python checks the Judge's citations, enforces the confidence limit and
   flags any recommendation language or unsupported figures.
"""

from app.agents.analysts import describe_analysis
from app.agents.evidence import check_claim, numbers_in, unsupported_numbers
from app.agents.judge_rules import (
    apply_confidence_cap,
    confidence_cap,
    insufficient_evidence_reason,
    recommendation_phrases,
)
from app.agents.llm_client import GeminiClient
from app.agents.news import describe_news
from app.schemas.agents import (
    AnalystReport,
    JudgeDecision,
    JudgeFinding,
    JudgeReport,
    RejectedPoint,
)
from app.schemas.financial import FinancialAnalysis
from app.schemas.news import NewsItem

JUDGE_RULES = """\
You are the Judge in a research tool for companies listed on the Colombo
Stock Exchange (CSE) in Sri Lanka. A Bull Analyst and a Bear Analyst have
each argued their case from the same financial data. Weigh both cases
against the data and decide which one the data supports better.

Rules you must follow:
1. Use ONLY the data in the message: the METRICS and, if given, the NEWS.
   The analysts' claims are arguments, not facts: check each one against
   the metrics and news it cites. News is media reporting, not audited
   data: it can explain the figures but never outweighs them.
2. Your verdict describes which case the evidence supports better. Keep
   the verdict, takeaways, summary, assessments and findings free of buy,
   sell or hold language and price targets.
   Separately, give an OUTLOOK (buy, hold or sell) with its reasoning: an
   AI prediction from the figures, the news and the valuation data, shown
   to the reader with a disclaimer. Base it on the evidence, not on hope:
   with interim, unaudited or thin data, or without valuation data, prefer
   "hold". Never give a price target. Add short checks a reader should make
   before acting on it.
3. Choose "insufficient_evidence" when the data is too thin, too short or
   too inconsistent to favour either case. This is a respected answer, not
   a failure. Choose "balanced" when both cases are well supported.
4. Your confidence must not exceed the CONFIDENCE LIMIT given in the
   message. Explain your confidence level in plain words.
5. Every key finding must cite metric ids copied exactly from the METRICS
   list, and only metrics that have a value. It may also cite news ids
   (e.g. news:2) for context.
6. Do not write figures in your text. Describe direction and size in words.
   Period labels may be used.
7. A side making few points is not by itself evidence for the other side.
   Judge the strength of the evidence, not the number of points.
8. Interim periods are compared only with the same months of the previous
   year. ROE and ROA for interim periods are not annualised.
9. Write for a busy reader. Give three to five short takeaways (at most 15
   words each) that explain the verdict at a glance, and a headline of at
   most 12 words for every key finding. Longer explanations go in the
   summary and the finding details.
"""


def run_judge(analysis: FinancialAnalysis, bull: AnalystReport, bear: AnalystReport,
              llm: GeminiClient | None = None,
              news: list[NewsItem] = ()) -> JudgeReport:
    """Weigh the two cases. `llm` lets tests pass a fake instead of Gemini."""
    reason = insufficient_evidence_reason(analysis, bull, bear)
    if reason:
        return JudgeReport(
            ticker=analysis.ticker,
            verdict="insufficient_evidence",
            confidence="low",
            confidence_explanation=reason,
            takeaways=[reason],
            summary=f"There is not enough evidence to judge. {reason}",
            bull_assessment=bull.summary,
            bear_assessment=bear.summary,
            key_findings=[],
            open_questions=analysis.missing_information,
        )

    llm = llm or GeminiClient()
    decision = llm.generate_structured(
        system_instruction=JUDGE_RULES,
        prompt=build_judge_prompt(analysis, bull, bear, news),
        response_model=JudgeDecision,
    )

    findings, rejected = [], []
    for draft in decision.key_findings:
        text = f"{draft.headline} {draft.finding}"
        check = check_claim(text, draft.evidence_ids, analysis, news)
        if check.reasons:
            rejected.append(RejectedPoint(headline=draft.headline, claim=draft.finding,
                                          evidence_ids=draft.evidence_ids,
                                          reasons=check.reasons))
        else:
            findings.append(JudgeFinding(headline=draft.headline, finding=draft.finding,
                                         favours=draft.favours, evidence=check.metrics,
                                         news=check.news))

    confidence, adjustments = apply_confidence_cap(decision.confidence, analysis)

    return JudgeReport(
        ticker=analysis.ticker,
        verdict=decision.verdict,
        confidence=confidence,
        confidence_explanation=decision.confidence_explanation,
        confidence_adjustments=adjustments,
        takeaways=decision.takeaways,
        summary=decision.summary,
        bull_assessment=decision.bull_assessment,
        bear_assessment=decision.bear_assessment,
        key_findings=findings,
        rejected_findings=rejected,
        open_questions=decision.open_questions,
        outlook=decision.outlook,
        outlook_reasoning=decision.outlook_reasoning,
        before_investing=decision.before_investing,
        warnings=_judge_warnings(decision, analysis, news),
        model_used=llm.last_model_used,
    )


def build_judge_prompt(analysis: FinancialAnalysis, bull: AnalystReport,
                       bear: AnalystReport, news: list[NewsItem] = ()) -> str:
    cap, cap_reasons = confidence_cap(analysis)
    lines = [
        describe_analysis(analysis),
        "",
        describe_news(list(news)),
        "",
        _describe_case("BULL CASE", bull),
        "",
        _describe_case("BEAR CASE", bear),
        "",
        f"CONFIDENCE LIMIT: at most {cap}.",
        *[f"- {reason}" for reason in cap_reasons],
        "",
        "Weigh both cases following your rules.",
    ]
    return "\n".join(lines)


def _describe_case(title: str, report: AnalystReport) -> str:
    lines = [f"{title}:", f"Summary: {report.summary}", "Points:"]
    for number, point in enumerate(report.points, start=1):
        ids = ", ".join([m.id for m in point.evidence] + [n.id for n in point.news])
        text = f"{point.headline}: {point.claim}" if point.headline else point.claim
        lines.append(f"{number}. {text} [evidence: {ids}]")
    if not report.points:
        lines.append("(no point passed the citation check)")
    if report.rejected_points:
        lines.append(f"({len(report.rejected_points)} point(s) were rejected by the "
                     "citation check and are not shown.)")
    lines.append("Caveats:")
    lines += [f"- {caveat}" for caveat in report.caveats] or ["- None"]
    return "\n".join(lines)


def _judge_warnings(decision: JudgeDecision, analysis: FinancialAnalysis,
                    news: list[NewsItem] = ()) -> list[str]:
    """Flag recommendation language anywhere, and unsupported figures in
    the free text (key findings are already checked by check_claim)."""
    labels = [p.label for p in analysis.periods]
    news_numbers = [n for item in news for n in numbers_in(item.text)]
    texts = {
        "summary": decision.summary,
        **{f"takeaway {n}": t for n, t in enumerate(decision.takeaways, 1)},
        "confidence explanation": decision.confidence_explanation,
        "Bull assessment": decision.bull_assessment,
        "Bear assessment": decision.bear_assessment,
        **{f"finding {n}": f"{f.headline} {f.finding}"
           for n, f in enumerate(decision.key_findings, 1)},
        **{f"open question {n}": q for n, q in enumerate(decision.open_questions, 1)},
        # The outlook is the one place where buy / hold / sell is expected.
        "outlook reasoning": decision.outlook_reasoning,
        **{f"check {n}": c for n, c in enumerate(decision.before_investing, 1)},
    }
    outlook_parts = {"outlook reasoning", *(f"check {n}" for n in
                                            range(1, len(decision.before_investing) + 1))}
    warnings = []
    for part, text in texts.items():
        for phrase in ([] if part in outlook_parts else recommendation_phrases(text)):
            warnings.append(f"The {part} uses recommendation language: '{phrase}'.")
        if not part.startswith("finding"):
            for written in unsupported_numbers(text, analysis.metrics, labels,
                                               news_numbers):
                warnings.append(f"The {part} mentions '{written}', "
                                "which matches no calculated metric.")
    return warnings
