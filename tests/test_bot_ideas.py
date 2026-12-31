"""Pruebas de la especificación 007 en el bot: comando «ideas», rubro vacío y límites.

Fixture: respuesta real capturada el 2026-12-02. El negocio sale de un .env de prueba.
"""

import urllib.error
from datetime import datetime

import pytest
from bot_fakes import (
    BOGOTA,
    GET_ME,
    SEND_OK,
    TODAY,
    TOKEN,
    FakeInternet,
    at_day,
    no_sleep,
    start,
    trends_of_the_day,
    updates_body,
)

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import google_trends, telegram
from tendencias_bot.config import BUSINESS_LIMIT
from tendencias_bot.domain.dates import pick_dates
from tendencias_bot.domain.ideas import pick_ideas
from tendencias_bot.domain.summary import build_summary
from tendencias_bot.domain.trend import Trend
from tendencias_bot.fechas import DATES
from tendencias_bot.palabras_fuera import BLOCKED_WORDS

DATE_LINE = "📅 Tendencias de Colombia del 2 de diciembre de 2026"
DATES_OF_THE_DAY = pick_dates(DATES, "CO", TODAY)


def ask(text, store, business, day=2, internet=None):
    internet = internet or FakeInternet({})
    return bot.reply_for(text, store, "CO", business, internet, no_sleep, at_day(day))


def day_with(term):
    return type("Day", (), {"trends": [Trend(term, 100, (5,))], "data_date": TODAY})()


@pytest.mark.parametrize("text", ["ideas", "Ideas", "IDEAS", " ideas ", textos.IDEAS_BUTTON])
def test_c1_the_command_gets_the_date_line_and_the_business(store, business, text):
    reply = ask(text, store, business)

    assert reply.text.splitlines()[:2] == [DATE_LINE, "Negocio: panadería en Bogotá"]
    assert reply.text == messages.ideas_message(
        pick_ideas(trends_of_the_day(), BLOCKED_WORDS),
        DATES_OF_THE_DAY,
        business,
        TODAY,
        TODAY,
        "CO",
    )
    assert reply.html is False


def test_c1b_a_trend_named_ideas_does_not_win_over_the_command(business):
    day = day_with("ideas")

    reply = bot._day_reply("ideas", day, TODAY, "CO", business)

    assert reply.text == messages.ideas_message(
        pick_ideas(day.trends, BLOCKED_WORDS), DATES_OF_THE_DAY, business, TODAY, TODAY, "CO"
    )
    assert reply.html is False


def test_c1b_a_phrase_with_ideas_is_not_the_command(store, business):
    reply = ask("dame ideas", store, business)
    summary = build_summary(trends_of_the_day())

    notice = textos.NOT_FOUND.format(text="dame ideas")
    assert reply.text == f"{notice}\n\n{messages.summary_message(summary, TODAY, TODAY, 'CO')}"
    assert reply.keyboard == telegram.categories_keyboard()


def test_c1b_the_category_buttons_are_checked_before_ideas(business):
    reply = bot._day_reply("deportes", day_with("deportes"), TODAY, "CO", business)

    assert "⚽ Deportes (0)" in reply.text


def write_env(tmp_path, business):
    env_file = tmp_path / ".env"
    env_file.write_text(f"TELEGRAM_BOT_TOKEN={TOKEN}\nRUBRO={business}\n", encoding="utf-8")
    return env_file


def test_c1c_a_business_over_the_limit_stops_before_any_request(tmp_path, monkeypatch, capsys):
    db_path = tmp_path / "data" / "tendencias.db"
    monkeypatch.setattr(bot, "DB_PATH", db_path)
    business = "secreto" + "a" * BUSINESS_LIMIT
    internet = FakeInternet({})

    with pytest.raises(SystemExit) as caught:
        bot.main(env_path=write_env(tmp_path, business), open_url=internet, sleep=no_sleep)

    assert caught.value.code == 1
    captured = capsys.readouterr()
    assert "200" in captured.err
    assert "RUBRO=panadería en Bogotá" in captured.err
    assert TOKEN not in captured.err + captured.out
    assert business not in captured.err + captured.out
    assert internet.telegram_requests == []
    assert internet.google_requests == []
    assert not db_path.exists()


def test_c1c_a_business_of_exactly_the_limit_lets_the_bot_start(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(bot, "DB_PATH", tmp_path / "data" / "tendencias.db")
    offline = FakeInternet({"getMe": [urllib.error.URLError("sin red")] * 3})

    with pytest.raises(SystemExit):
        bot.main(
            env_path=write_env(tmp_path, "a" * BUSINESS_LIMIT), open_url=offline, sleep=no_sleep
        )

    assert [r.full_url.rsplit("/", 1)[-1] for r in offline.telegram_requests] == ["getMe"] * 3
    assert textos.BUSINESS_TOO_LONG not in capsys.readouterr().err


def test_c5_an_empty_business_gets_the_explanation_without_asking_google(store, empty_business):
    internet = FakeInternet({})

    reply = ask("ideas", store, empty_business, internet=internet)

    assert reply == bot.Reply(messages.no_business_message(), telegram.remove_keyboard())
    assert "RUBRO=panadería en Bogotá" in reply.text
    assert internet.google_requests == []


def test_c5_the_summary_a_category_and_see_others_still_work(store, empty_business):
    summary = build_summary(trends_of_the_day())

    today = ask("Tendencias de hoy", store, empty_business)
    category = ask("deportes", store, empty_business)
    others = ask("ver otras", store, empty_business)

    assert today.text == messages.summary_message(summary, TODAY, TODAY, "CO")
    assert category.text.startswith(DATE_LINE) and "Deportes" in category.text
    assert others.text == messages.others_message(summary, TODAY, TODAY, "CO")


def test_c7_old_data_adds_the_stale_notice_to_the_ideas(store, business):
    ask("hola", store, business, day=2)
    broken = FakeInternet({}, internal=[b"<html>sin datos</html>"])

    reply = ask("ideas", store, business, day=3, internet=broken)

    assert textos.STALE_NOTICE.format(date=messages.format_date(TODAY)) in reply.text
    assert "Negocio: panadería en Bogotá" in reply.text


def test_c7_without_data_the_ideas_say_there_are_no_trends(store, business):
    limited = urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, 429, "x", {}, None
    )
    internet = FakeInternet({}, internal=[limited], rss=[limited])

    reply = ask("ideas", store, business, internet=internet)

    lines = reply.text.split("\n")
    assert lines[0] == "Negocio: panadería en Bogotá"
    assert textos.DATES_TITLE in lines
    assert lines[-2:] == [textos.TRENDS_TITLE, messages.no_data_message()]
    assert not any(line.startswith("📅") for line in lines)
    assert reply.keyboard == telegram.remove_keyboard()


def test_c8_ideas_after_a_query_today_make_no_google_request_and_one_reply(store, business):
    ask("hola", store, business)
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1, "ideas")], "sendMessage": [SEND_OK]}
    )

    start(internet, store, business, 1)

    assert internet.google_requests == []
    assert len(internet.sent("sendMessage")) == 1
    assert internet.sent_texts()[0].splitlines()[1] == "Negocio: panadería en Bogotá"


def test_c10_the_ideas_remove_the_keyboard_and_the_summary_has_seven_buttons(store, business):
    ideas = ask("ideas", store, business)
    summary = ask("Tendencias de hoy", store, business)

    assert ideas.keyboard == {"remove_keyboard": True}
    buttons = [b["text"] for row in summary.keyboard["keyboard"] for b in row]
    assert len(buttons) == 7
    assert textos.IDEAS_BUTTON in buttons


def test_c11_with_colombia_in_january_the_dates_come_before_the_trends(store, business):
    clock = lambda: datetime(2027, 1, 4, 9, 0, tzinfo=BOGOTA)  # noqa: E731

    reply = bot.reply_for("ideas", store, "CO", business, FakeInternet({}), no_sleep, clock)

    expected = "\n\n".join(
        [
            "Negocio: panadería en Bogotá",
            "🗓️ Fechas que vienen\n"
            "1. 6 ene · Día de Reyes (en 2 días)\n"
            "2. 25 ene · Regreso a clases (en 21 días)",
            "🔥 Tendencias de hoy\n1. ⚽",
        ]
    )
    assert expected in reply.text
