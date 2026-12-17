"""Tests for the News Researcher and for citing news in a claim."""

import pytest

from app.agents.evidence import check_claim
from app.agents.llm_client import LLMRequestError
from app.agents.news import extract_news_items, run_news_researcher
from app.schemas.news import NewsItem, SearchSupport, WebSearchResult, WebSource
from app.services.financial_service import calculate_metrics

SOURCES = [
    WebSource(title="Factory", domain="economynext.com", uri="https://economynext.com/1"),
    WebSource(title="Index", domain="cse.lk", uri="https://cse.lk/2"),
    WebSource(title="Not a web page", uri=""),
]


def result_for(lines, supported):
    """A search answer with `lines`; supported[i] = source indices for line i."""
    return WebSearchResult(
        text="\n".join(lines), sources=SOURCES,
        supports=[SearchSupport(text=line, source_indices=indices)
                  for line, indices in zip(lines, supported) if indices],
    )


def test_items_keep_scope_date_text_and_sources():
    lines = ["- [COMPANY] 2026-11-12: Test Co opened a factory.",
             "- [MARKET] undated: The ASPI rose to a record."]
    items = extract_news_items(result_for(lines, [[0], [1]]))

    assert [i.id for i in items] == ["news:1", "news:2"]
    assert items[0].scope == "company" and items[0].date == "2026-11-12"
    assert items[0].text == "Test Co opened a factory."
    assert items[0].sources[0].domain == "economynext.com"
    assert items[1].scope == "market" and items[1].date is None


def test_lines_without_a_source_are_dropped():
    lines = ["- [COMPANY] 2026-11-12: Backed by a source.",
             "- [COMPANY] 2026-11-13: No source at all.",
             "- [COMPANY] 2026-11-14: Only a non-web chunk."]
    items = extract_news_items(result_for(lines, [[0], [], [2]]))
    assert [i.text for i in items] == ["Backed by a source."]


def test_text_that_is_not_a_news_line_is_ignored():
    lines = ["Here is the news I found:", "- [COMPANY] 2026-11-12: A real item."]
    items = extract_news_items(result_for(lines, [[0], [0]]))
    assert len(items) == 1


def test_a_support_covering_part_of_a_line_counts_and_sources_are_not_repeated():
    line = "- [COMPANY] 2026-11-12: Test Co opened a factory in Kandy."
    result = WebSearchResult(text=line, sources=SOURCES, supports=[
        SearchSupport(text="Test Co opened a factory", source_indices=[0]),
        SearchSupport(text="in Kandy", source_indices=[0, 1]),
    ])
    items = extract_news_items(result)
    assert [s.uri for s in items[0].sources] == ["https://economynext.com/1", "https://cse.lk/2"]


def test_at_most_six_company_items():
    lines = [f"- [COMPANY] 2026-11-{n:02d}: Item {n}." for n in range(1, 10)]
    assert len(extract_news_items(result_for(lines, [[0]] * 9))) == 6


class SearchLLM:
    last_model_used = "fake-model"

    def __init__(self, outcome):
        self.outcome = outcome

    def search_web(self, *, system_instruction, prompt):
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return self.outcome


@pytest.fixture
def analysis(standard_company):
    return calculate_metrics(standard_company)


def test_a_failed_search_never_stops_the_analysis(analysis):
    digest = run_news_researcher(analysis, SearchLLM(LLMRequestError("429 quota")))
    assert digest.status == "unavailable"
    assert digest.items == []
    assert "financial figures only" in digest.note


def test_a_search_with_no_sourced_items_says_so(analysis):
    digest = run_news_researcher(analysis, SearchLLM(WebSearchResult(text="NONE")))
    assert digest.status == "none"


def test_found_news_is_numbered_and_records_the_model(analysis):
    line = "- [COMPANY] 2026-11-12: Test Co opened a factory."
    digest = run_news_researcher(analysis, SearchLLM(result_for([line], [[0]])))
    assert digest.status == "found"
    assert digest.items[0].id == "news:1"
    assert digest.model_used == "fake-model"


# ---- Citing news in a claim ----------------------------------------------

NEWS = [NewsItem(id="news:1", scope="company", text="The government raised the tax to 18%.",
                 date="2026-11-12", sources=[SOURCES[0]])]


def test_a_claim_may_cite_news(analysis):
    check = check_claim("A higher tax may pressure margins.", ["news:1"], analysis, NEWS)
    assert check.reasons == []
    assert check.news[0].id == "news:1"


def test_an_unknown_news_id_is_rejected(analysis):
    check = check_claim("Something happened.", ["news:9"], analysis, NEWS)
    assert check.reasons == ["'news:9' is not a known news item."]


def test_a_number_printed_in_the_cited_news_is_allowed(analysis):
    check = check_claim("The tax rose to 18%.", ["news:1"], analysis, NEWS)
    assert check.reasons == []


def test_a_number_not_in_the_cited_news_is_rejected(analysis):
    check = check_claim("The tax rose to 25%.", ["news:1"], analysis, NEWS)
    assert check.reasons == ["The figure '25' does not match any cited metric or news item."]


def test_news_numbers_only_count_when_the_news_is_cited(analysis):
    # 18 appears in the news, but this claim does not cite it.
    check = check_claim("Revenue grew 18%.", ["revenue_growth@FY2024/25"], analysis, NEWS)
    assert check.reasons


def test_valuation_lines_are_kept_as_valuation_items():
    lines = ["- [VALUATION] 2026-12-17: The share closed at LKR 19.50.",
             "- [COMPANY] 2026-12-01: Test Co paid a dividend."]
    items = extract_news_items(result_for(lines, [[1], [0]]))
    assert [i.scope for i in items] == ["valuation", "company"]
    assert items[0].text == "The share closed at LKR 19.50."
