import json

import pytest
from bot_fakes import (
    GET_ME,
    SEND_OK,
    FakeInternet,
    at_day,
    no_sleep,
    start,
    updates_body,
)

from tendencias_bot import bot, textos
from tendencias_bot.adapters import telegram


def sent_bodies(internet):
    return [json.loads(r.data) for r in internet.sent("sendMessage")]


def chat(*texts):
    return FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(n, text) for n, text in enumerate(texts, 1)],
            "sendMessage": [SEND_OK] * len(texts),
        }
    )


def test_an_unrecognized_text_gets_the_summary_with_the_categories_keyboard(store, business):
    internet = chat("hola")

    start(internet, store, business, 1)

    body = sent_bodies(internet)[0]
    assert body["text"].splitlines()[-1] == textos.DETAIL_INVITE
    assert body["reply_markup"] == telegram.categories_keyboard()
    assert "parse_mode" not in body


def test_start_still_carries_only_the_today_button(store, business):
    internet = chat("/start")

    start(internet, store, business, 1)

    assert sent_bodies(internet)[0]["reply_markup"] == telegram.today_keyboard()


@pytest.mark.parametrize("text", ["⚽ Deportes", "deportes"])
def test_a_category_label_or_name_gets_the_detail(store, text, business):
    internet = chat(text)

    start(internet, store, business, 1)

    body = sent_bodies(internet)[0]
    assert "⚽ Deportes (68)" in body["text"]
    assert "…y 58 más" in body["text"]
    assert body["parse_mode"] == "HTML"
    assert body["reply_markup"] == telegram.remove_keyboard()


def test_a_name_inside_a_phrase_gets_the_summary(store, business):
    internet = chat("quiero deportes")

    start(internet, store, business, 1)

    body = sent_bodies(internet)[0]
    assert body["text"].splitlines()[-1] == textos.DETAIL_INVITE
    assert body["reply_markup"] == telegram.categories_keyboard()


def test_see_others_removes_the_keyboard(store, business):
    internet = chat("Ver otras")

    start(internet, store, business, 1)

    body = sent_bodies(internet)[0]
    assert body["reply_markup"] == telegram.remove_keyboard()
    assert "parse_mode" not in body


def test_cancel_says_done_removes_the_keyboard_and_does_not_query_google(store, business):
    internet = chat("Cancelar")

    start(internet, store, business, 1)

    body = sent_bodies(internet)[0]
    assert body["text"] == textos.CANCELLED
    assert body["reply_markup"] == telegram.remove_keyboard()
    assert internet.google_requests == []


def test_each_message_sends_one_reply_and_google_is_queried_twice_a_day(store, business):
    internet = chat("hola", "deportes", "Ver otras", "Cancelar")

    start(internet, store, business, 4, at_day())

    assert len(internet.sent("sendMessage")) == 4
    assert len(internet.google_requests) == 2


def test_the_reply_for_cancel_needs_no_google_data(store, business):
    internet = FakeInternet({})

    reply = bot.reply_for("cancelar", store, "CO", business, internet, no_sleep, at_day())

    assert reply == bot.Reply(textos.CANCELLED, telegram.remove_keyboard())
