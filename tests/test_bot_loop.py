import json
import logging
import re
import urllib.error
import urllib.parse

import pytest
from bot_fakes import (
    CHAT_ID,
    GET_ME,
    SEND_OK,
    TOKEN,
    FakeInternet,
    at_day,
    no_sleep,
    photo_body,
    start,
    unauthorized,
    updates_body,
)

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.telegram import TokenRejected, build_get_me_request


def test_the_get_me_request_is_a_get_without_a_body():
    request = build_get_me_request(TOKEN)

    assert request.get_method() == "GET"
    assert request.full_url == f"https://api.telegram.org/bot{TOKEN}/getMe"


def test_the_first_message_of_the_day_queries_google_twice_and_the_next_none(store, business):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2)],
            "sendMessage": [SEND_OK, SEND_OK],
        }
    )

    start(internet, store, business, max_updates=1)
    assert internet.google_requests == [
        google_trends.build_internal_request("CO").full_url,
        google_trends.build_rss_request("CO").full_url,
    ]
    internet.telegram["getMe"] = [GET_ME]
    internet.telegram["getUpdates"] = [updates_body(2)]
    start(internet, store, business, max_updates=1)

    assert len(internet.google_requests) == 2
    assert len(internet.sent("sendMessage")) == 2


def test_each_message_gets_exactly_one_reply_and_the_loop_asks_one_update_at_a_time(
    store, business
):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(10, "/start"), updates_body(11), updates_body(12)],
            "sendMessage": [SEND_OK] * 3,
        }
    )

    start(internet, store, business, max_updates=3)

    assert len(internet.sent("sendMessage")) == 3
    assert len(internet.sent("getMe")) == 1
    queries = [urllib.parse.parse_qs(urllib.parse.urlsplit(r.full_url).query)
               for r in internet.sent("getUpdates")[:3]]  # fmt: skip
    assert [q["limit"] for q in queries] == [["1"], ["1"], ["1"]]
    assert [q["offset"][0] for q in queries][1:] == ["11", "12"]
    assert internet.sent_texts()[0] == messages.start_message("CO")


def test_the_reply_goes_to_the_chat_that_wrote(store, business):
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1)], "sendMessage": [SEND_OK]}
    )

    start(internet, store, business, max_updates=1)

    assert json.loads(internet.sent("sendMessage")[0].data)["chat_id"] == CHAT_ID


def test_a_rejected_token_stops_the_bot_and_never_shows_the_token(store, caplog, business):
    internet = FakeInternet({"getMe": [unauthorized()]})

    with caplog.at_level(logging.DEBUG), pytest.raises(TokenRejected) as caught:
        start(internet, store, business, max_updates=1)

    assert TOKEN not in str(caught.value)
    assert TOKEN not in caplog.text
    assert internet.sent("getUpdates") == []


def test_a_message_that_cannot_be_sent_is_logged_and_the_next_one_is_answered(
    store, caplog, business
):
    failure = urllib.error.URLError(f"sin conexión en {TOKEN}")
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2)],
            "sendMessage": [failure, failure, failure, SEND_OK],
        }
    )

    with caplog.at_level(logging.DEBUG):
        start(internet, store, business, max_updates=2)

    assert len(internet.sent("sendMessage")) == 4
    assert any(record.levelno >= logging.WARNING for record in caplog.records)
    assert TOKEN not in caplog.text


def test_an_update_without_text_gets_no_reply_but_the_offset_advances(store, business):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [photo_body(20), updates_body(21)],
            "sendMessage": [SEND_OK],
        }
    )

    start(internet, store, business, max_updates=2)

    assert len(internet.sent("sendMessage")) == 1
    second_query = urllib.parse.urlsplit(internet.sent("getUpdates")[1].full_url).query
    assert urllib.parse.parse_qs(second_query)["offset"] == ["21"]


def test_the_log_counts_the_google_queries_and_the_messages_answered(store, caplog, business):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2), updates_body(3)],
            "sendMessage": [SEND_OK] * 3,
        }
    )

    with caplog.at_level(logging.INFO):
        start(internet, store, business, max_updates=3)

    summaries = [r.getMessage() for r in caplog.records if "Google" in r.getMessage()]
    assert any(re.search(r"\b2\b", m) and re.search(r"\b3\b", m) for m in summaries)
    assert store.count_answer("2026-12-02") == 4


def test_main_without_a_token_prints_the_clear_text_and_exits_with_code_1(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(bot, "DB_PATH", tmp_path / "data" / "tendencias.db")

    with pytest.raises(SystemExit) as caught:
        bot.main(env_path=tmp_path / "missing.env")

    assert caught.value.code == 1
    assert textos.MISSING_TOKEN in capsys.readouterr().err


def test_main_without_internet_at_startup_shows_a_clear_text_and_exits_with_code_1(
    tmp_path, monkeypatch, capsys, caplog
):
    monkeypatch.setattr(bot, "DB_PATH", tmp_path / "data" / "tendencias.db")
    env_file = tmp_path / ".env"
    env_file.write_text(f"TELEGRAM_BOT_TOKEN={TOKEN}\n", encoding="utf-8")
    offline = FakeInternet({"getMe": [urllib.error.URLError(f"sin red en {TOKEN}")] * 3})

    with caplog.at_level(logging.DEBUG), pytest.raises(SystemExit) as caught:
        bot.main(env_path=env_file, open_url=offline, sleep=no_sleep)

    assert caught.value.code == 1
    captured = capsys.readouterr()
    assert textos.TELEGRAM_ERROR in captured.err
    assert TOKEN not in captured.err + captured.out + caplog.text


def test_when_getupdates_fails_the_bot_logs_waits_and_answers_the_next_update(
    store, caplog, business
):
    failure = urllib.error.URLError(f"sin red en {TOKEN}")
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [failure, failure, failure, updates_body(1)],
            "sendMessage": [SEND_OK],
        }
    )
    waits = []

    with caplog.at_level(logging.DEBUG):
        bot.run_bot(TOKEN, store, "CO", business, internet, waits.append, at_day(), max_updates=1)

    assert len(internet.sent("sendMessage")) == 1
    assert any(record.levelno >= logging.WARNING for record in caplog.records)
    assert TOKEN not in caplog.text
    assert waits[:2] == [2, 4]
    assert len(waits) == 3 and 4 < waits[2] <= 60
