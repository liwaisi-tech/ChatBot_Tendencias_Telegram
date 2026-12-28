import logging
import urllib.parse
from datetime import timedelta

from bot_fakes import CHAT_ID, GET_ME, SEND_OK, TOKEN, FakeInternet, at_day, start, updates_body

from tendencias_bot import textos

STARTED_AT = int(at_day()().timestamp())
OLD = STARTED_AT - 3600
NEW = STARTED_AT + 60


def get_updates_queries(internet):
    return [
        urllib.parse.parse_qs(urllib.parse.urlsplit(r.full_url).query)
        for r in internet.sent("getUpdates")
    ]


def test_an_old_message_gets_no_reply_no_google_query_and_the_offset_advances(store, business):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(30, date=OLD), updates_body(31, date=OLD)],
            "sendMessage": [],
        }
    )

    start(internet, store, business, max_updates=2)

    assert internet.sent("sendMessage") == []
    assert internet.google_requests == []
    assert get_updates_queries(internet)[1]["offset"] == ["31"]


def test_a_message_sent_after_the_bot_started_is_answered(store, business):
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1, date=NEW)], "sendMessage": [SEND_OK]}
    )

    start(internet, store, business, max_updates=1)

    assert len(internet.sent("sendMessage")) == 1


def test_two_old_messages_then_a_new_one_get_exactly_one_reply_one_update_at_a_time(
    store, business
):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [
                updates_body(40, date=OLD),
                updates_body(41, date=OLD),
                updates_body(42, date=NEW),
            ],
            "sendMessage": [SEND_OK],
        }
    )

    start(internet, store, business, max_updates=3)

    assert len(internet.sent("sendMessage")) == 1
    assert [q["limit"] for q in get_updates_queries(internet)[:3]] == [["1"], ["1"], ["1"]]


def test_a_message_without_date_is_answered_as_a_new_one(store, business):
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1)], "sendMessage": [SEND_OK]}
    )

    start(internet, store, business, max_updates=1)

    assert len(internet.sent("sendMessage")) == 1


def test_ignoring_an_old_message_is_logged_without_its_text_chat_or_token(store, caplog, business):
    secret_text = "texto privado del mensaje viejo"
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(50, text=secret_text, date=OLD)],
            "sendMessage": [],
        }
    )

    with caplog.at_level(logging.DEBUG):
        start(internet, store, business, max_updates=1)

    assert textos.BOT_OLD_MESSAGE_IGNORED in caplog.text
    assert secret_text not in caplog.text
    assert str(CHAT_ID) not in caplog.text
    assert TOKEN not in caplog.text


def test_a_message_sent_in_the_same_second_the_bot_started_is_answered(store, business):
    started_mid_second = at_day()() + timedelta(milliseconds=700)
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1, date=STARTED_AT)],
            "sendMessage": [SEND_OK],
        }
    )

    start(internet, store, business, max_updates=1, now=lambda: started_mid_second)

    assert len(internet.sent("sendMessage")) == 1
