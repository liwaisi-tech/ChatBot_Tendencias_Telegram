import urllib.error

from bot_fakes import (
    TODAY,
    FakeInternet,
    at_day,
    no_sleep,
    trends_of_the_day,
)

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import google_trends, telegram
from tendencias_bot.domain.summary import build_summary


def test_start_gets_the_greeting_with_the_keyboard(store, business):
    internet = FakeInternet({})

    reply = bot.reply_for("/start", store, "CO", business, internet, no_sleep, at_day())

    assert reply == bot.Reply(messages.start_message("CO"), telegram.today_keyboard())
    assert internet.google_requests == []


def test_see_others_gets_the_list_of_other_topics(store, business):
    internet = FakeInternet({})
    summary = build_summary(trends_of_the_day())

    reply = bot.reply_for("VER OTRAS ", store, "CO", business, internet, no_sleep, at_day())

    assert reply.text == messages.others_message(summary, TODAY, TODAY, "CO")
    assert reply.keyboard == telegram.remove_keyboard()
    assert reply.html is False


def test_any_other_text_gets_the_summary_with_its_date_line(store, business):
    internet = FakeInternet({})
    summary = build_summary(trends_of_the_day())

    reply = bot.reply_for("hola, ¿qué hay?", store, "CO", business, internet, no_sleep, at_day())
    text = reply.text

    assert reply.keyboard == telegram.categories_keyboard()
    notice = textos.NOT_FOUND.format(text="hola, ¿qué hay?")
    assert text == f"{notice}\n\n{messages.summary_message(summary, TODAY, TODAY, 'CO')}"
    assert textos.DATE_LINE.format(country="Colombia", date=messages.format_date(TODAY)) in text


def test_an_old_capture_is_shown_with_the_stale_notice(store, business):
    bot.reply_for("hola", store, "CO", business, FakeInternet({}), no_sleep, at_day(2))
    broken = FakeInternet({}, internal=[b"<html>sin datos</html>"])

    reply = bot.reply_for("hola", store, "CO", business, broken, no_sleep, at_day(3))

    assert textos.STALE_NOTICE.format(date=messages.format_date(TODAY)) in reply.text


def test_without_data_the_reply_says_there_are_no_trends(store, business):
    limited = urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, 429, "x", {}, None
    )
    internet = FakeInternet({}, internal=[limited], rss=[limited])

    reply = bot.reply_for("hola", store, "CO", business, internet, no_sleep, at_day())

    assert reply == bot.Reply(messages.no_data_message(), None)


def test_c14_the_greeting_names_ideas_and_topics(store, business):
    reply = bot.reply_for("/start", store, "CO", business, FakeInternet({}), no_sleep, at_day())

    assert reply.text.endswith(
        "Escribe «ideas» para ver tendencias útiles para tu negocio, "
        "o «temas» para ver los temas que puedes pedir."
    )
    assert reply.text.startswith("¡Hola! 👋 Te cuento de qué habla Colombia hoy")
