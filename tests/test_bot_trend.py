"""Pruebas de la especificación 005: detalle de una tendencia.

Fixture: respuesta real capturada el 2026-12-02.
"""

import json

import pytest
from bot_fakes import (
    GET_ME,
    SEND_OK,
    TODAY,
    FakeInternet,
    at_day,
    no_sleep,
    start,
    trends_of_the_day,
    updates_body,
)

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import telegram
from tendencias_bot.domain.summary import build_summary
from tendencias_bot.domain.trend import Headline, Trend

YESTERDAY_TEXT = "1 de diciembre de 2026"


def chat(*texts):
    return FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(n, text) for n, text in enumerate(texts, 1)],
            "sendMessage": [SEND_OK] * len(texts),
        }
    )


def reply_to(text, store, business, day=2):
    return bot.reply_for(text, store, "CO", business, FakeInternet({}), no_sleep, at_day(day))


def term_block(term):
    trend = next(item for item in trends_of_the_day() if item.term == term)
    return "\n".join(messages.trend_detail_message(trend, TODAY, TODAY, "CO").splitlines()[2:])


@pytest.mark.parametrize("text", ["locutor", "Locutor", "LOCUTOR", "  locutor  ", "🔎 locutor"])
def test_c2_a_trend_name_gets_its_detail(store, text, business):
    reply = reply_to(text, store, business)

    assert reply.text.splitlines()[0] == "📅 Tendencias de Colombia del 2 de diciembre de 2026"
    assert reply.text.splitlines()[2] == "• locutor (10 mil+)"
    assert "news.google.com/search?q=locutor" in reply.text
    assert "• " not in reply.text.split("• locutor", 1)[1]


def test_c2_the_name_ignores_accents(store, business):
    reply = reply_to("Contraloria General de la Republica", store, business)

    assert reply.text.splitlines()[2] == "• contraloría general de la república (1 mil+)"


def test_c2_a_trend_of_any_category_matches(store, business):
    reply = reply_to("Chelsea - Crystal Palace", store, business)

    assert reply.text.splitlines()[2] == "• chelsea - crystal palace (10 mil+)"


def test_c2_a_name_inside_a_phrase_does_not_match(store, business):
    reply = reply_to("qué pasó con locutor", store, business)

    assert reply.text.startswith("🤔 No encontré «qué pasó con locutor»")


def test_c3_the_detail_has_the_date_a_blank_line_and_one_block(store, business):
    reply = reply_to("locutor", store, business)

    assert reply.text.splitlines()[:2] == [
        "📅 Tendencias de Colombia del 2 de diciembre de 2026",
        "",
    ]
    assert reply.text.splitlines()[2:] == term_block("locutor").splitlines()
    assert reply.html is True


def test_c3_the_detail_shows_the_headline_and_the_link():
    headline = Headline("Titular | Fuente", "Fuente", "https://x.test/a")
    trend = Trend("tema", 2000, (5,), (headline,))

    lines = messages.trend_detail_message(trend, TODAY, TODAY, "CO").splitlines()

    assert lines[2:] == [
        "• tema (2 mil+)",
        "  📰 Titular — Fuente",
        '  <a href="https://news.google.com/search?q=tema&amp;hl=es-419&amp;gl=CO'
        '&amp;ceid=CO:es-419">🔎 ver más</a>',
    ]


def test_c3_a_trend_without_headline_shows_only_term_and_link():
    lines = messages.trend_detail_message(Trend("tema", 100, (5,)), TODAY, TODAY, "CO").splitlines()

    assert len(lines) == 4
    assert lines[2] == "• tema (100+)"
    assert "ver más" in lines[3]


def test_c3_special_characters_do_not_break_the_format():
    trend = Trend('a<b>&"c"', 100, (5,))

    text = messages.trend_detail_message(trend, TODAY, TODAY, "CO")

    assert "• a&lt;b&gt;&amp;&quot;c&quot; (100+)" in text
    assert "<b>" not in text


def test_c4_two_names_that_normalize_equal_give_the_one_with_more_volume():
    trends = [Trend("medico", 100, (5,)), Trend("médico", 5000, (5,))]

    assert messages.find_trend("MEDICO", trends) == trends[1]


def test_c4_a_tie_gives_the_first_one_from_google():
    trends = [Trend("medico", 100, (5,)), Trend("médico", 100, (5,))]

    assert messages.find_trend("medico", trends) == trends[0]


def test_c4_no_match_gives_none():
    assert messages.find_trend("hola", [Trend("tema", 1, (5,))]) is None


def day_with(term):
    return type("Day", (), {"trends": [Trend(term, 100, (5,))], "data_date": TODAY})()


def test_c1_others_without_others_has_no_invite():
    summary = build_summary([Trend("n", 1, (14,))])

    assert textos.TREND_INVITE not in messages.others_message(summary, TODAY, TODAY, "CO")


def test_c5_a_trend_named_like_see_others_still_gets_the_list(business):
    day = day_with("ver otras")

    reply = bot._day_reply("ver otras", day, TODAY, "CO", business)

    assert reply.text == messages.others_message(build_summary(day.trends), TODAY, TODAY, "CO")


def test_c5_a_trend_named_cancel_still_says_done(store, business):
    """«cancelar» se resuelve antes de leer las tendencias: ninguna puede ganarle."""
    internet = FakeInternet({})

    reply = bot.reply_for("cancelar", store, "CO", business, internet, no_sleep, at_day())

    assert reply.text == textos.CANCELLED
    assert reply.keyboard == telegram.remove_keyboard()
    assert internet.google_requests == []


def test_c5_a_category_name_beats_a_trend_with_that_name(business):
    reply = bot._day_reply("deportes", day_with("deportes"), TODAY, "CO", business)

    assert "⚽ Deportes (0)" in reply.text


def test_c5_a_trend_beats_the_today_button_text(business):
    reply = bot._day_reply(
        "tendencias de hoy", day_with("tendencias de hoy"), TODAY, "CO", business
    )

    assert reply.text.splitlines()[2] == "• tendencias de hoy (100+)"


def test_c6_an_unknown_text_gets_the_notice_and_the_summary(store, business):
    reply = reply_to("hola", store, business)
    summary = build_summary(trends_of_the_day())
    expected = textos.NOT_FOUND.format(text="hola") + "\n\n"
    expected += messages.summary_message(summary, TODAY, TODAY, "CO")

    assert reply.text == expected
    assert reply.text.startswith("🤔 No encontré «hola» entre las tendencias de hoy.")
    assert reply.keyboard == telegram.categories_keyboard()
    assert reply.html is False


def test_c6_a_long_text_is_cut_at_60_characters():
    summary = build_summary([Trend("tema", 1, (5,))])
    text = "x" * 61

    message = messages.not_found_message(text, summary, TODAY, TODAY, "CO")

    assert message.splitlines()[0].startswith(f"🤔 No encontré «{'x' * 60}…»")
    assert "x" * 61 not in message


def test_c6_a_text_of_60_characters_is_not_cut():
    summary = build_summary([Trend("tema", 1, (5,))])

    message = messages.not_found_message("x" * 60, summary, TODAY, TODAY, "CO")

    assert f"«{'x' * 60}»" in message


def test_c6_the_whole_message_fits_in_telegram(store, business):
    reply = reply_to("y" * 3000, store, business)

    assert len(reply.text) <= messages.TELEGRAM_LIMIT


def test_c7_the_today_button_gets_the_plain_summary(store, business):
    reply = reply_to(textos.TODAY_BUTTON, store, business)
    summary = build_summary(trends_of_the_day())

    assert reply.text == messages.summary_message(summary, TODAY, TODAY, "CO")
    assert reply.keyboard == telegram.categories_keyboard()


def test_c8_the_trend_detail_removes_the_keyboard(store, business):
    reply = reply_to("locutor", store, business)

    assert reply.keyboard == telegram.remove_keyboard()


def test_c9_old_data_adds_the_stale_notice_to_the_detail_and_the_not_found(store, business):
    reply_to("locutor", store, business, day=2)
    broken = FakeInternet({}, internal=[b"<html>sin datos</html>"])

    detail = bot.reply_for("locutor", store, "CO", business, broken, no_sleep, at_day(3))
    missing = bot.reply_for("hola", store, "CO", business, broken, no_sleep, at_day(3))

    notice = textos.STALE_NOTICE.format(date="2 de diciembre de 2026")
    assert detail.text.splitlines()[0] == notice
    assert detail.text.splitlines()[3] == "• locutor (10 mil+)"
    assert notice in missing.text


def test_c10_each_message_sends_one_reply_and_google_is_queried_twice(store, business):
    internet = chat("locutor", "hola", "tendencias de hoy")

    start(internet, store, business, 3, at_day())

    assert len(internet.sent("sendMessage")) == 3
    assert len(internet.google_requests) == 2
    body = json.loads(internet.sent("sendMessage")[0].data)
    assert body["parse_mode"] == "HTML"
