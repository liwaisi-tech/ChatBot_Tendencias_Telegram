"""Shared fakes for the bot tests: only the outside world (Telegram, Google, clock) is faked."""

import http.client
import json
import urllib.error
import urllib.parse
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from tendencias_bot import bot
from tendencias_bot.adapters import google_trends

TOKEN = "123456:FAKE-token-for-tests"
CHAT_ID = 555000111
BOGOTA = ZoneInfo("America/Bogota")
FIXTURES = Path(__file__).parent / "fixtures"
PAGE = (FIXTURES / "trends_internal_2026-12-02.html").read_bytes()
RSS = (FIXTURES / "trends_rss_2026-12-02.xml").read_bytes()
GET_ME = (FIXTURES / "telegram_get_me_2026-12-27.json").read_bytes()
SEND_OK = (FIXTURES / "telegram_send_message_2026-12-27.json").read_bytes()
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
            google_trends.build_internal_request("CO").full_url: list(internal),
            google_trends.build_rss_request("CO").full_url: list(rss),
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


def updates_body(update_id, text="Tendencias de hoy", date=None):
    message = {"chat": {"id": CHAT_ID}, "text": text}
    if date is not None:
        message["date"] = date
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


def start(internet, store, business, max_updates, now=None):
    bot.run_bot(
        TOKEN, store, "CO", business, internet, no_sleep, now or at_day(), max_updates=max_updates
    )


def trends_of_the_day():
    return google_trends.parse_trending_page(PAGE)
