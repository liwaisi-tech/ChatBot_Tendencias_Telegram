"""Pruebas del país en los textos (C5, C5b y C8 de la especificación 006)."""

from datetime import date

import pytest

from tendencias_bot import messages, textos
from tendencias_bot.domain.categories import BotCategory
from tendencias_bot.domain.summary import build_summary
from tendencias_bot.domain.trend import Trend

DAY = date(2027, 1, 16)
DATE_LINE_PE = "📅 Tendencias de Perú del 16 de enero de 2027"
SPORTS_TREND = Trend("tema", 2000, (17,))


def peru_summary():
    return build_summary([SPORTS_TREND, Trend("otro", 10, (14,))])


def test_c5_summary_says_the_country_in_the_date_line():
    message = messages.summary_message(peru_summary(), DAY, DAY, "PE")

    assert message.splitlines()[0] == DATE_LINE_PE


def test_c5_stale_summary_keeps_the_country_in_the_date_line():
    message = messages.summary_message(peru_summary(), date(2027, 1, 15), DAY, "PE")

    assert "⚠️" in message.splitlines()[0]
    assert message.splitlines()[1] == "📅 Tendencias de Perú del 15 de enero de 2027"


def test_c5_see_others_says_the_country():
    message = messages.others_message(build_summary([Trend("n", 1, (14,))]), DAY, DAY, "PE")

    assert message.splitlines()[0] == DATE_LINE_PE


def test_c5_category_detail_says_the_country():
    message = messages.detail_message(BotCategory.SPORTS, [SPORTS_TREND], DAY, DAY, "PE")

    assert message.splitlines()[0] == DATE_LINE_PE


def test_c5_trend_detail_says_the_country():
    message = messages.trend_detail_message(SPORTS_TREND, DAY, DAY, "PE")

    assert message.splitlines()[0] == DATE_LINE_PE


def test_c5_not_found_says_the_country():
    message = messages.not_found_message("nada", peru_summary(), DAY, DAY, "PE")

    assert DATE_LINE_PE in message.splitlines()
    assert "Colombia" not in message


def test_c5b_start_names_the_country_and_not_colombia():
    message = messages.start_message("PE")

    assert "Te cuento de qué habla Perú hoy" in message
    assert "Colombia" not in message


def test_c5b_bot_command_description_names_no_fixed_country():
    assert "Colombia" not in textos.BOT_COMMAND_DESCRIPTION
    assert "país configurado" in textos.BOT_COMMAND_DESCRIPTION


def test_c8_news_url_uses_the_country():
    assert messages.news_url("año nuevo", "PE") == (
        "https://news.google.com/search?q=a%C3%B1o+nuevo&hl=es-419&gl=PE&ceid=PE:es-419"
    )


@pytest.mark.parametrize("country", ["CO", "PE", "CL", "VE", "AR", "MX"])
def test_c8_every_see_more_link_of_the_detail_uses_the_country(country):
    detail = messages.detail_message(BotCategory.SPORTS, [SPORTS_TREND], DAY, DAY, country)
    single = messages.trend_detail_message(SPORTS_TREND, DAY, DAY, country)

    expected = f"gl={country}&amp;ceid={country}:es-419"
    assert expected in detail
    assert expected in single


def test_c5_summary_says_mexico_in_the_date_line():
    message = messages.summary_message(peru_summary(), DAY, DAY, "MX")

    assert message.splitlines()[0] == "📅 Tendencias de México del 16 de enero de 2027"
