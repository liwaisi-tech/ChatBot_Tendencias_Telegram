"""Pruebas para unir los titulares del RSS con las tendencias de la página (C13)."""

from pathlib import Path

from tendencias_bot.adapters.google_trends import parse_trending_page, parse_trends_rss
from tendencias_bot.domain.headlines import attach_headlines
from tendencias_bot.domain.trend import Headline, Trend

FIXTURES = Path(__file__).parent / "fixtures"


def test_real_fixtures_attach_headlines_to_8_of_126_trends_in_order():
    page = parse_trending_page((FIXTURES / "trends_internal_2026-12-02.html").read_text("utf-8"))
    rss = parse_trends_rss((FIXTURES / "trends_rss_2026-12-02.xml").read_text("utf-8"))

    result = attach_headlines(page, rss)

    assert [trend.term for trend in result] == [trend.term for trend in page]
    with_headlines = [trend for trend in result if trend.headlines]
    assert len(result) == 126
    assert len(with_headlines) == 8
    assert all(len(trend.headlines) == 3 for trend in with_headlines)


def test_match_ignores_case_and_unmatched_keeps_no_headlines():
    headline = Headline("Titular", "Fuente", "https://example.com/a")
    page = [Trend("Medellín Hoy", 100, (1,)), Trend("otra", 50, None)]
    rss = [Trend("medellín hoy", 100, None, (headline,))]

    result = attach_headlines(page, rss)

    assert result[0] == Trend("Medellín Hoy", 100, (1,), (headline,))
    assert result[1].headlines == ()
