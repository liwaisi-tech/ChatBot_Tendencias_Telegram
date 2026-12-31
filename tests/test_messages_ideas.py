"""Pruebas del mensaje de ideas (C1, C4, C6 y C7 de la especificación 007).

Fixture: respuesta real capturada el 2026-12-02.
"""

from datetime import date
from pathlib import Path

import pytest

from tendencias_bot import textos
from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.config import BUSINESS_LIMIT, load_business
from tendencias_bot.domain.dates import UpcomingDate, pick_dates
from tendencias_bot.domain.ideas import pick_ideas
from tendencias_bot.domain.trend import Trend
from tendencias_bot.fechas import DATES
from tendencias_bot.ideas_temas import has_ideas_word
from tendencias_bot.messages import (
    TELEGRAM_LIMIT,
    ideas_message,
    no_business_message,
)
from tendencias_bot.palabras_fuera import BLOCKED_WORDS

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"
DAY = date(2026, 12, 2)
BUSINESS = "panadería en Bogotá"

JAN_4 = date(2027, 1, 4)
SOME_DATES = [
    UpcomingDate(date(2026, 12, 3), "Mañana", (), 21),
    UpcomingDate(date(2026, 12, 25), "Navidad", (), 42),
]

EXAMPLE = """📅 Tendencias de Colombia del 4 de enero de 2027
Negocio: panadería en Bogotá

🗓️ Fechas que vienen
1. 6 ene · Día de Reyes (en 2 días)
2. 25 ene · Regreso a clases (en 21 días)

🔥 Tendencias de hoy
1. ⚽ barcelona - atlético madrid (200 mil+)
2. 🔖 2 de diciembre (20 mil+)
3. 🎬 locutor (10 mil+)
4. 🔖 declaración (10 mil+)
5. 🔖 puente (2 mil+)"""


@pytest.fixture
def business(tmp_path):
    path = tmp_path / ".env"
    path.write_text(f"RUBRO={BUSINESS}\n", encoding="utf-8")
    return load_business(path)


def test_spec_example_with_the_real_fixture(business):
    trends = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

    dates = pick_dates(DATES, "CO", JAN_4)

    message = ideas_message(pick_ideas(trends, BLOCKED_WORDS), dates, business, JAN_4, JAN_4, "CO")

    assert message == EXAMPLE


def test_starts_with_the_date_line_then_the_business(business):
    lines = ideas_message([Trend("a", 5, (4,))], SOME_DATES, business, DAY, DAY, "CO").split("\n")

    assert lines[0] == "📅 Tendencias de Colombia del 2 de diciembre de 2026"
    assert lines[1] == "Negocio: panadería en Bogotá"
    assert lines[2] == ""


def test_lines_are_numbered_with_emoji_and_volume(business):
    trends = [Trend("partido", 1_500_000, (17,)), Trend("sin volumen", None, (11,))]

    message = ideas_message(trends, SOME_DATES, business, DAY, DAY, "CO")

    lines = message.split("\n\n")[-1].split("\n")
    assert lines == [
        textos.TRENDS_TITLE,
        "1. ⚽ partido (1 millón+)",
        "2. 🔖 sin volumen",
    ]


def test_other_category_uses_the_bookmark_emoji(business):
    message = ideas_message([Trend("algo", 100, (11,))], SOME_DATES, business, DAY, DAY, "CO")

    assert message.endswith(f"1. {textos.IDEAS_OTHERS_EMOJI} algo (100+)")


def test_fits_telegram_with_the_longest_business_and_long_terms():
    business = "n" * BUSINESS_LIMIT
    trends = [Trend(f"{number}" + "t" * 99, 2_000_000, (number,)) for number in range(1, 6)]

    long_dates = [UpcomingDate(date(2026, 12, 3), "f" * 60, (), 21)] * 3

    message = ideas_message(trends, long_dates, business, DAY, DAY, "CO")

    assert len(message) <= TELEGRAM_LIMIT
    assert message.count("f" * 60) == 3
    assert all(f"{number}. " in message for number in range(1, 6))


def test_no_ideas_says_there_is_nothing_to_publish(business):
    message = ideas_message([], SOME_DATES, business, DAY, DAY, "CO")

    assert message == (
        "📅 Tendencias de Colombia del 2 de diciembre de 2026\n"
        "Negocio: panadería en Bogotá\n\n"
        "🗓️ Fechas que vienen\n"
        "1. 3 dic · Mañana (mañana)\n"
        "2. 25 dic · Navidad (en 23 días)\n\n"
        "🔥 Tendencias de hoy\n" + textos.NO_IDEAS
    )


def test_old_data_keeps_the_stale_notice_first(business):
    message = ideas_message(
        [Trend("a", 5, (4,))], SOME_DATES[1:], business, DAY, date(2026, 12, 3), "CO"
    )

    lines = message.split("\n")
    assert lines[0] == textos.STALE_NOTICE.format(date="2 de diciembre de 2026")
    assert lines[1].startswith("📅 Tendencias de Colombia")
    assert lines[2] == "Negocio: panadería en Bogotá"
    assert "1. 25 dic · Navidad (en 22 días)" in lines


def test_message_is_plain_text_without_html_escaping(business):
    message = ideas_message([Trend("a & b <c>", 5, (4,))], SOME_DATES, business, DAY, DAY, "CO")

    assert "1. 🎬 a & b <c> (5+)" in message


def test_no_business_message_explains_how_to_set_it():
    message = no_business_message()

    assert message == textos.NO_BUSINESS
    assert "RUBRO=panadería en Bogotá" in message
    assert "arrancar" in message


@pytest.mark.parametrize(
    "text", ["ideas", "Ideas", "IDEAS", " ideas ", "Ideas para mi negocio", "💡 ideas"]
)
def test_recognizes_the_ideas_command(text):
    assert has_ideas_word(text)


@pytest.mark.parametrize("text", ["ideal", "", "resumen"])
def test_other_texts_are_not_the_ideas_command(text):
    assert not has_ideas_word(text)


@pytest.mark.parametrize("text", ["dame ideas", "ideas para"])
def test_phrases_with_the_word_ideas_are_the_ideas_command(text):
    assert has_ideas_word(text)


def test_c14_today_and_tomorrow_are_written_in_words():
    dates = [
        UpcomingDate(date(2027, 1, 6), "Día de Reyes", (), 21),
        UpcomingDate(date(2027, 1, 7), "Otra", (), 21),
    ]

    message = ideas_message([], dates, BUSINESS, JAN_4, date(2027, 1, 6), "CO")

    assert "1. 6 ene · Día de Reyes (hoy)" in message
    assert "2. 7 ene · Otra (mañana)" in message


def test_c6_with_few_trends_the_dates_section_is_complete():
    message = ideas_message([Trend("a", 5, (4,))], SOME_DATES, BUSINESS, DAY, DAY, "CO")

    assert "1. 3 dic · Mañana (mañana)\n2. 25 dic · Navidad (en 23 días)" in message
    assert message.endswith("🔥 Tendencias de hoy\n1. 🎬 a (5+)")


def test_c16_without_dates_the_section_says_so():
    message = ideas_message([Trend("a", 5, (4,))], [], BUSINESS, DAY, DAY, "CO")

    assert f"🗓️ Fechas que vienen\n{textos.NO_DATES}\n\n🔥" in message
