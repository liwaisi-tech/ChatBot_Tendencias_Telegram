"""Pruebas de los mensajes del bot (C1 y C3 a C10 de la especificación 002).

Fixture: respuesta real capturada el 2026-12-02.
"""

from datetime import date
from pathlib import Path

import pytest

from tendencias_bot import textos
from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.domain.summary import build_summary
from tendencias_bot.domain.trend import Trend
from tendencias_bot.messages import (
    format_date,
    format_volume,
    is_see_others,
    no_data_message,
    others_message,
    start_message,
    summary_message,
)

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"
TODAY = date(2026, 12, 7)
YESTERDAY = date(2026, 12, 6)
TELEGRAM_LIMIT = 4096


def trend(term, volume=None, category=5):
    return Trend(term, volume, (category,))


@pytest.mark.parametrize(
    ("volume", "expected"),
    [
        (100, "100+"),
        (1000, "1 mil+"),
        (20000, "20 mil+"),
        (200000, "200 mil+"),
        (1000000, "1 millón+"),
        (2000000, "2 millones+"),
    ],
)
def test_volume_is_rounded_in_spanish(volume, expected):
    assert format_volume(volume) == expected


def test_date_is_written_in_spanish():
    assert format_date(date(2026, 12, 7)) == "7 de diciembre de 2026"
    assert format_date(date(2027, 1, 1)) == "1 de enero de 2027"


def test_summary_shows_the_four_categories_with_emoji_total_and_top():
    trends = [trend("Elecciones", 200000, 14), trend("Clásico", 50000, 17)]

    lines = summary_message(build_summary(trends), TODAY, TODAY, "CO").splitlines()

    assert lines[0] == "📅 Tendencias de Colombia del 7 de diciembre de 2026"
    assert "📰 Noticias y política (1)" in lines
    assert "• Elecciones (200 mil+)" in lines
    assert "⚽ Deportes (1)" in lines
    assert "• Clásico (50 mil+)" in lines
    assert "🎬 Entretenimiento (0)" in lines
    assert "🔬 Ciencia y tecnología (0)" in lines
    assert lines.index("📰 Noticias y política (1)") < lines.index("⚽ Deportes (1)")


def test_a_trend_without_volume_shows_only_the_term():
    message = summary_message(build_summary([trend("Solo término", None, 14)]), TODAY, TODAY, "CO")

    assert "• Solo término\n" in message + "\n"
    assert "Solo término (" not in message


def test_an_empty_category_says_there_are_no_trends_today():
    message = summary_message(build_summary([trend("Gol", 10, 17)]), TODAY, TODAY, "CO")

    assert "🎬 Entretenimiento (0)\nsin tendencias hoy" in message


def test_others_line_counts_others_and_explains_how_to_see_them():
    trends = [trend("a", 1), trend("b", 2), Trend("sin", 3, None)]

    last = summary_message(build_summary(trends), TODAY, TODAY, "CO").splitlines()[-3]

    assert last == "🗂️ Otros (2). Escribe «ver otras» para verlas."


def test_summary_has_no_notice_when_data_is_from_today():
    message = summary_message(build_summary([]), TODAY, TODAY, "CO")

    assert "⚠️" not in message


def test_summary_warns_before_the_date_when_data_is_old():
    message = summary_message(build_summary([]), YESTERDAY, TODAY, "CO")
    lines = message.splitlines()

    assert lines[0] == (
        "⚠️ Google no pudo entregar las tendencias de hoy. "
        "Te muestro las del 6 de diciembre de 2026."
    )
    assert lines[1] == "📅 Tendencias de Colombia del 6 de diciembre de 2026"


def test_summary_of_the_real_fixture_fits_in_one_telegram_message():
    trends = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

    message = summary_message(build_summary(trends), date(2026, 12, 2), date(2026, 12, 2), "CO")

    assert len(message) <= TELEGRAM_LIMIT
    assert message.count("• ") <= 20


def test_others_message_lists_them_by_volume_with_the_date():
    trends = [trend("poco", 100), trend("mucho", 20000), trend("sin", None)]

    lines = others_message(build_summary(trends), TODAY, TODAY, "CO").splitlines()

    assert lines[0] == "📅 Tendencias de Colombia del 7 de diciembre de 2026"
    assert lines[-5:] == [
        "• mucho (20 mil+)",
        "• poco (100+)",
        "• sin",
        "",
        textos.TREND_INVITE,
    ]


def test_others_message_has_the_stale_notice_when_data_is_old():
    message = others_message(build_summary([trend("a", 1)]), YESTERDAY, TODAY, "CO")

    assert message.startswith("⚠️ Google no pudo entregar las tendencias de hoy.")


def test_others_message_without_others_says_so():
    message = others_message(build_summary([trend("n", 1, 14)]), TODAY, TODAY, "CO")

    assert textos.NO_OTHERS in message


def test_others_message_never_passes_the_telegram_limit():
    trends = [trend(f"tendencia larga número {index:04d}", 1000) for index in range(500)]

    message = others_message(build_summary(trends), TODAY, TODAY, "CO")

    assert len(message) <= TELEGRAM_LIMIT
    shown = message.count("• ")
    assert 0 < shown < 500
    assert message.endswith(f"…y {500 - shown} más\n\n{textos.TREND_INVITE}")


def test_others_message_that_fits_is_not_cut():
    trends = [trend(f"t{index}", 1000) for index in range(10)]

    message = others_message(build_summary(trends), TODAY, TODAY, "CO")

    assert message.count("• ") == 10
    assert "…y" not in message


def test_no_data_message_is_plain_and_not_technical():
    message = no_data_message()

    assert message == textos.NO_DATA
    assert "error" not in message.lower()
    assert "429" not in message


def test_start_message_explains_what_the_bot_does():
    message = start_message("CO")

    assert message == textos.START.format(country="Colombia")
    assert textos.TODAY_BUTTON == "Tendencias de hoy"
    assert "Colombia" in message


@pytest.mark.parametrize(
    "text", ["ver otras", "Ver otras", "VER OTRAS", "  ver otras  ", "ver otras ", "Ver Otrás"]
)
def test_see_others_is_recognized(text):
    assert is_see_others(text)


@pytest.mark.parametrize("text", ["", "ver", "otras", "ver otras cosas", "hola", "/start"])
def test_other_texts_are_not_see_others(text):
    assert not is_see_others(text)


def test_summary_without_others_hides_the_others_line():
    message = summary_message(build_summary([trend("n", 1, 14)]), TODAY, TODAY, "CO")

    assert "Otros" not in message
    assert "ver otras" not in message
