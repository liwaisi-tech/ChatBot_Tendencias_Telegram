"""Pruebas del detalle de una categoría (C1, C2, C3 a C6, C8 y C10 de la especificación 004).

Fixtures: respuestas reales capturadas el 2026-12-02.
"""

import html
from datetime import date
from pathlib import Path

import pytest

from tendencias_bot import textos
from tendencias_bot.adapters.google_trends import parse_trending_page, parse_trends_rss
from tendencias_bot.domain.categories import BotCategory
from tendencias_bot.domain.headlines import attach_headlines
from tendencias_bot.domain.summary import build_summary, category_trends
from tendencias_bot.domain.trend import Headline, Trend
from tendencias_bot.messages import (
    category_for,
    detail_message,
    headline_line,
    is_cancel,
    is_see_others,
    news_url,
    summary_message,
)

FIXTURES = Path(__file__).parent / "fixtures"
DAY = date(2026, 12, 2)
YESTERDAY = date(2026, 12, 1)
TELEGRAM_LIMIT = 4096
SPORTS = BotCategory.SPORTS


def real_trends():
    page = parse_trending_page((FIXTURES / "trends_internal_2026-12-02.html").read_text("utf-8"))
    rss = parse_trends_rss((FIXTURES / "trends_rss_2026-12-02.xml").read_text("utf-8"))
    return attach_headlines(page, rss)


def sports(count, term="gol", headlines=()):
    return [Trend(f"{term} {index:04d}", 1000, (17,), headlines) for index in range(count)]


@pytest.mark.parametrize(
    ("text", "category"),
    [
        ("deportes", BotCategory.SPORTS),
        ("DEPORTES", BotCategory.SPORTS),
        (" Deportes ", BotCategory.SPORTS),
        ("⚽ Deportes", BotCategory.SPORTS),
        ("ciencia y tecnologia", BotCategory.SCIENCE_TECH),
        ("ciencia", BotCategory.SCIENCE_TECH),
        ("🔬 Ciencia y tecnología", BotCategory.SCIENCE_TECH),
        ("noticias", BotCategory.NEWS_POLITICS),
        ("Noticias y política", BotCategory.NEWS_POLITICS),
        ("📰 Noticias y política", BotCategory.NEWS_POLITICS),
        ("entretenimiento", BotCategory.ENTERTAINMENT),
    ],
)
def test_category_names_are_recognized(text, category):
    assert category_for(text) == category


@pytest.mark.parametrize(
    "text", ["quiero deportes", "ver otras", "hola", "", "⚽", "ciencia ficcion"]
)
def test_other_texts_are_not_a_category(text):
    assert category_for(text) is None


def test_see_others_ignores_a_leading_emoji():
    assert is_see_others("🗂️ Ver otras")


@pytest.mark.parametrize("text", ["Cancelar", " CANCELAR ", "cancelar"])
def test_cancel_is_recognized(text):
    assert is_cancel(text)


@pytest.mark.parametrize("text", ["cancelar todo", "", "deportes"])
def test_other_texts_are_not_cancel(text):
    assert not is_cancel(text)


def test_summary_ends_with_the_detail_invitation():
    message = summary_message(build_summary([Trend("a", 1, (17,))]), DAY, DAY, "CO")

    assert message.splitlines()[-1] == textos.DETAIL_INVITE
    assert message.splitlines()[-2] == ""


def test_real_sports_detail_shows_ten_trends_and_how_many_are_left():
    trends = category_trends(real_trends(), SPORTS)

    lines = detail_message(SPORTS, trends, DAY, DAY, "CO").splitlines()

    assert len(trends) == 68
    assert lines[0] == "📅 Tendencias de Colombia del 2 de diciembre de 2026"
    assert lines[2] == "⚽ Deportes (68)"
    assert sum(line.startswith("• ") for line in lines) == 10
    assert lines[3] == "• barcelona - atlético madrid (200 mil+)"
    assert lines[-1] == "…y 58 más"


def test_first_headline_is_shown_with_its_source():
    trends = [x for x in category_trends(real_trends(), SPORTS) if x.term.startswith("atlético n")]

    lines = detail_message(SPORTS, trends, DAY, DAY, "CO").splitlines()

    start = lines.index("• atlético nacional - santa fe (2 mil+)")
    assert lines[start + 1].startswith("  📰 Nacional - Santa Fe: fecha, horario")
    assert lines[start + 1].endswith(" — AS Colombia")
    assert lines[start + 2].startswith('  <a href="https://news.google.com/search?q=')
    assert lines[start + 2].endswith(">🔎 ver más</a>")


def test_a_trend_without_headlines_has_no_headline_line():
    message = detail_message(SPORTS, sports(1), DAY, DAY, "CO")

    assert "📰" not in message
    assert "• gol 0000 (1 mil+)\n  <a href=" in message


def test_three_trends_are_all_shown_without_the_remainder():
    message = detail_message(SPORTS, sports(3), DAY, DAY, "CO")

    assert message.count("• ") == 3
    assert "⚽ Deportes (3)" in message
    assert "…y" not in message


def test_an_empty_category_says_there_are_no_trends_today():
    message = detail_message(BotCategory.ENTERTAINMENT, [], DAY, DAY, "CO")

    assert "🎬 Entretenimiento (0)\nsin tendencias hoy" in message
    assert "<a href" not in message


def test_headline_line_with_source():
    assert headline_line(Headline("Gol", "AS", "u")) == "  📰 Gol — AS"


def test_headline_line_without_source_shows_only_the_title():
    assert headline_line(Headline("Gol", None, "u")) == "  📰 Gol"


def test_headline_line_removes_the_repeated_source_suffix():
    line = headline_line(Headline("Gran victoria | El Colombiano", "El Colombiano", "u"))

    assert line == "  📰 Gran victoria — El Colombiano"


def test_headline_line_keeps_a_suffix_of_another_source():
    line = headline_line(Headline("Gran victoria | Otro", "El Colombiano", "u"))

    assert line == "  📰 Gran victoria | Otro — El Colombiano"


def test_headline_line_escapes_html():
    line = headline_line(Headline('<b>"Gol"</b> & más', "A<B", "u"))

    assert "<b>" not in line
    assert line == "  📰 &lt;b&gt;&quot;Gol&quot;&lt;/b&gt; &amp; más — A&lt;B"


def test_news_url_encodes_the_term():
    assert news_url("año nuevo", "CO") == (
        "https://news.google.com/search?q=a%C3%B1o+nuevo&hl=es-419&gl=CO&ceid=CO:es-419"
    )


def test_the_link_opens_the_encoded_search_of_the_term():
    trends = [Trend("año nuevo", 1000, (17,))]

    message = detail_message(SPORTS, trends, DAY, DAY, "CO")

    assert f'  <a href="{html.escape(news_url("año nuevo", "CO"))}">🔎 ver más</a>' in message


def test_terms_with_html_characters_are_escaped():
    trends = [Trend('<b>"a" & b>', 1000, (17,))]

    message = detail_message(SPORTS, trends, DAY, DAY, "CO")

    assert "<b>" not in message
    assert "• &lt;b&gt;&quot;a&quot; &amp; b&gt; (1 mil+)" in message
    assert 'href="https://news.google.com/search?q=%3Cb%3E' in message


def test_the_detail_has_the_stale_notice_when_data_is_old():
    message = detail_message(SPORTS, sports(1), YESTERDAY, DAY, "CO")
    lines = message.splitlines()

    assert lines[0].startswith("⚠️ Google no pudo entregar las tendencias de hoy.")
    assert lines[1] == "📅 Tendencias de Colombia del 1 de diciembre de 2026"


def test_the_detail_has_no_notice_when_data_is_from_today():
    assert "⚠️" not in detail_message(SPORTS, sports(1), DAY, DAY, "CO")


def test_the_detail_never_passes_the_telegram_limit():
    long_title = "titular larguísimo " * 20
    headline = Headline(long_title, "Fuente", "u")
    trends = sports(10, "término " + "x" * 120, (headline,))

    message = detail_message(SPORTS, trends, DAY, DAY, "CO")

    shown = message.count("• ")
    assert len(message) <= TELEGRAM_LIMIT
    assert 0 < shown < 10
    assert message.endswith(f"…y {10 - shown} más")


def test_the_remainder_counts_trends_cut_by_size_and_by_the_limit_of_ten():
    headline = Headline("titular larguísimo " * 20, "Fuente", "u")
    trends = sports(40, "término " + "x" * 120, (headline,))

    message = detail_message(SPORTS, trends, DAY, DAY, "CO")

    assert len(message) <= TELEGRAM_LIMIT
    assert message.endswith(f"…y {40 - message.count('• ')} más")
