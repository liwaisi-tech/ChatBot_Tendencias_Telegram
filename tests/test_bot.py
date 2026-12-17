import http.client
import json
import logging
import re
import urllib.error
import urllib.parse
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.adapters.telegram import TokenRejected, build_get_me_request
from tendencias_bot.domain.summary import build_summary

TOKEN = "123456:FAKE-token-for-tests"
CHAT_ID = 555000111
BOGOTA = ZoneInfo("America/Bogota")
FIXTURES = Path(__file__).parent / "fixtures"
PAGE = (FIXTURES / "trends_internal_2026-12-02.html").read_bytes()
RSS = (FIXTURES / "trends_rss_2026-12-02.xml").read_bytes()
GET_ME = (FIXTURES / "telegram_get_me_doc_2026-12-07.json").read_bytes()
SEND_OK = (FIXTURES / "telegram_send_message_doc_2026-12-07.json").read_bytes()
TODAY = date(2026, 12, 2)


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


class FakeInternet:
    """Answers Telegram by method name and Google by address, and keeps every request."""

    def __init__(self, telegram, internal=(PAGE,), rss=(RSS,)):
        self.telegram = {method: list(steps) for method, steps in telegram.items()}
        self.google = {
            google_trends.INTERNAL_URL: list(internal),
            google_trends.RSS_URL: list(rss),
        }
        self.telegram_requests = []
        self.google_requests = []

    def __call__(self, request, timeout=None):
        url = urllib.parse.urlsplit(request.full_url)
        if url.netloc == "api.telegram.org":
            self.telegram_requests.append(request)
            steps = self.telegram[url.path.rsplit("/", 1)[-1]]
        else:
            self.google_requests.append(request.full_url)
            steps = self.google[request.full_url]
        step = steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return FakeResponse(step)

    def sent(self, method):
        return [
            r
            for r in self.telegram_requests
            if urllib.parse.urlsplit(r.full_url).path.endswith("/" + method)
        ]

    def sent_texts(self):
        return [json.loads(r.data)["text"] for r in self.sent("sendMessage")]


def updates_body(update_id, text="Tendencias de hoy"):
    message = {"chat": {"id": CHAT_ID}, "text": text}
    return json.dumps(
        {"ok": True, "result": [{"update_id": update_id, "message": message}]}
    ).encode()


def photo_body(update_id):
    message = {"chat": {"id": CHAT_ID}, "photo": []}
    return json.dumps(
        {"ok": True, "result": [{"update_id": update_id, "message": message}]}
    ).encode()


def unauthorized():
    url = f"https://api.telegram.org/bot{TOKEN}/getMe"
    return urllib.error.HTTPError(url, 401, "x", http.client.HTTPMessage(), None)


def at_day(day=2, hour=9):
    return lambda: datetime(2026, 12, day, hour, 0, tzinfo=BOGOTA)


def no_sleep(seconds):
    pass


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")


def start(internet, store, max_updates, now=None):
    bot.run_bot(TOKEN, store, internet, no_sleep, now or at_day(), max_updates=max_updates)


def trends_of_the_day():
    return google_trends.parse_trending_page(PAGE)


def test_the_get_me_request_is_a_get_without_a_body():
    request = build_get_me_request(TOKEN)

    assert request.get_method() == "GET"
    assert request.full_url == f"https://api.telegram.org/bot{TOKEN}/getMe"


def test_start_gets_the_greeting_with_the_keyboard(store):
    internet = FakeInternet({})

    reply = bot.reply_for("/start", store, internet, no_sleep, at_day())

    assert reply == (messages.start_message(), True)
    assert internet.google_requests == []


def test_see_others_gets_the_list_of_other_topics(store):
    internet = FakeInternet({})
    summary = build_summary(trends_of_the_day())

    text, _ = bot.reply_for("VER OTRAS ", store, internet, no_sleep, at_day())

    assert text == messages.others_message(summary, TODAY, TODAY)


def test_any_other_text_gets_the_summary_with_its_date_line(store):
    internet = FakeInternet({})
    summary = build_summary(trends_of_the_day())

    text, _ = bot.reply_for("hola, ¿qué hay?", store, internet, no_sleep, at_day())

    assert text == messages.summary_message(summary, TODAY, TODAY)
    assert textos.DATE_LINE.format(date=messages.format_date(TODAY)) in text


def test_an_old_capture_is_shown_with_the_stale_notice(store):
    bot.reply_for("hola", store, FakeInternet({}), no_sleep, at_day(2))
    broken = FakeInternet({}, internal=[b"<html>sin datos</html>"])

    text, _ = bot.reply_for("hola", store, broken, no_sleep, at_day(3))

    assert textos.STALE_NOTICE.format(date=messages.format_date(TODAY)) in text


def test_without_data_the_reply_says_there_are_no_trends(store):
    limited = urllib.error.HTTPError(google_trends.INTERNAL_URL, 429, "x", {}, None)
    internet = FakeInternet({}, internal=[limited], rss=[limited])

    reply = bot.reply_for("hola", store, internet, no_sleep, at_day())

    assert reply == (messages.no_data_message(), False)


def test_the_first_message_of_the_day_queries_google_twice_and_the_next_none(store):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2)],
            "sendMessage": [SEND_OK, SEND_OK],
        }
    )

    start(internet, store, max_updates=1)
    assert internet.google_requests == [google_trends.INTERNAL_URL, google_trends.RSS_URL]
    internet.telegram["getMe"] = [GET_ME]
    internet.telegram["getUpdates"] = [updates_body(2)]
    start(internet, store, max_updates=1)

    assert len(internet.google_requests) == 2
    assert len(internet.sent("sendMessage")) == 2


def test_each_message_gets_exactly_one_reply_and_the_loop_asks_one_update_at_a_time(store):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(10, "/start"), updates_body(11), updates_body(12)],
            "sendMessage": [SEND_OK] * 3,
        }
    )

    start(internet, store, max_updates=3)

    assert len(internet.sent("sendMessage")) == 3
    assert len(internet.sent("getMe")) == 1
    queries = [urllib.parse.parse_qs(urllib.parse.urlsplit(r.full_url).query)
               for r in internet.sent("getUpdates")[:3]]  # fmt: skip
    assert [q["limit"] for q in queries] == [["1"], ["1"], ["1"]]
    assert [q["offset"][0] for q in queries][1:] == ["11", "12"]
    assert internet.sent_texts()[0] == messages.start_message()


def test_the_reply_goes_to_the_chat_that_wrote(store):
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1)], "sendMessage": [SEND_OK]}
    )

    start(internet, store, max_updates=1)

    assert json.loads(internet.sent("sendMessage")[0].data)["chat_id"] == CHAT_ID


def test_a_rejected_token_stops_the_bot_and_never_shows_the_token(store, caplog):
    internet = FakeInternet({"getMe": [unauthorized()]})

    with caplog.at_level(logging.DEBUG), pytest.raises(TokenRejected) as caught:
        start(internet, store, max_updates=1)

    assert TOKEN not in str(caught.value)
    assert TOKEN not in caplog.text
    assert internet.sent("getUpdates") == []


def test_a_message_that_cannot_be_sent_is_logged_and_the_next_one_is_answered(store, caplog):
    failure = urllib.error.URLError(f"sin conexión en {TOKEN}")
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2)],
            "sendMessage": [failure, failure, failure, SEND_OK],
        }
    )

    with caplog.at_level(logging.DEBUG):
        start(internet, store, max_updates=2)

    assert len(internet.sent("sendMessage")) == 4
    assert any(record.levelno >= logging.WARNING for record in caplog.records)
    assert TOKEN not in caplog.text


def test_an_update_without_text_gets_no_reply_but_the_offset_advances(store):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [photo_body(20), updates_body(21)],
            "sendMessage": [SEND_OK],
        }
    )

    start(internet, store, max_updates=2)

    assert len(internet.sent("sendMessage")) == 1
    second_query = urllib.parse.urlsplit(internet.sent("getUpdates")[1].full_url).query
    assert urllib.parse.parse_qs(second_query)["offset"] == ["21"]


def test_the_log_counts_the_google_queries_and_the_messages_answered(store, caplog):
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1), updates_body(2), updates_body(3)],
            "sendMessage": [SEND_OK] * 3,
        }
    )

    with caplog.at_level(logging.INFO):
        start(internet, store, max_updates=3)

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


def test_when_getupdates_fails_the_bot_logs_waits_and_answers_the_next_update(store, caplog):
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
        bot.run_bot(TOKEN, store, internet, waits.append, at_day(), max_updates=1)

    assert len(internet.sent("sendMessage")) == 1
    assert any(record.levelno >= logging.WARNING for record in caplog.records)
    assert TOKEN not in caplog.text
    assert waits[:2] == [2, 4]
    assert len(waits) == 3 and 4 < waits[2] <= 60
