"""Pruebas del mensaje de ideas (C1, C4, C6 y C7 de la especificación 007).

Fixture: respuesta real capturada el 2026-12-02.
"""

from datetime import date
from pathlib import Path

import pytest

from tendencias_bot import textos
from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.config import BUSINESS_LIMIT, load_business
from tendencias_bot.domain.ideas import pick_ideas
from tendencias_bot.domain.trend import Trend
from tendencias_bot.messages import (
    TELEGRAM_LIMIT,
    ideas_message,
    is_ideas,
    no_business_message,
)

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"
DAY = date(2026, 12, 2)
BUSINESS = "panadería en Bogotá"

EXAMPLE = """📅 Tendencias de Colombia del 2 de diciembre de 2026
Negocio: panadería en Bogotá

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

    message = ideas_message(pick_ideas(trends), business, DAY, DAY, "CO")

    assert message == EXAMPLE


def test_starts_with_the_date_line_then_the_business(business):
    lines = ideas_message([Trend("a", 5, (4,))], business, DAY, DAY, "CO").split("\n")

    assert lines[0] == "📅 Tendencias de Colombia del 2 de diciembre de 2026"
    assert lines[1] == "Negocio: panadería en Bogotá"
    assert lines[2] == ""


def test_lines_are_numbered_with_emoji_and_volume(business):
    trends = [Trend("partido", 1_500_000, (17,)), Trend("sin volumen", None, (11,))]

    lines = ideas_message(trends, business, DAY, DAY, "CO").split("\n")[3:]

    assert lines == ["1. ⚽ partido (1 millón+)", "2. 🔖 sin volumen"]


def test_other_category_uses_the_bookmark_emoji(business):
    message = ideas_message([Trend("algo", 100, (11,))], business, DAY, DAY, "CO")

    assert message.endswith(f"1. {textos.IDEAS_OTHERS_EMOJI} algo (100+)")


def test_fits_telegram_with_the_longest_business_and_long_terms():
    business = "n" * BUSINESS_LIMIT
    trends = [Trend(f"{number}" + "t" * 99, 2_000_000, (number,)) for number in range(1, 6)]

    message = ideas_message(trends, business, DAY, DAY, "CO")

    assert len(message) <= TELEGRAM_LIMIT
    assert all(f"{number}. " in message for number in range(1, 6))


def test_no_ideas_says_there_is_nothing_to_publish(business):
    message = ideas_message([], business, DAY, DAY, "CO")

    assert message == (
        "📅 Tendencias de Colombia del 2 de diciembre de 2026\n"
        "Negocio: panadería en Bogotá\n\n" + textos.NO_IDEAS
    )


def test_old_data_keeps_the_stale_notice_first(business):
    message = ideas_message([Trend("a", 5, (4,))], business, DAY, date(2026, 12, 3), "CO")

    lines = message.split("\n")
    assert lines[0] == textos.STALE_NOTICE.format(date="2 de diciembre de 2026")
    assert lines[1].startswith("📅 Tendencias de Colombia")
    assert lines[2] == "Negocio: panadería en Bogotá"


def test_message_is_plain_text_without_html_escaping(business):
    message = ideas_message([Trend("a & b <c>", 5, (4,))], business, DAY, DAY, "CO")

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
    assert is_ideas(text)


@pytest.mark.parametrize("text", ["dame ideas", "ideas para", "", "resumen"])
def test_other_texts_are_not_the_ideas_command(text):
    assert not is_ideas(text)
