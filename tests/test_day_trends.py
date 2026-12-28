import json
import logging
import re
import urllib.error
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from tendencias_bot import textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.day_trends import get_day_trends
from tendencias_bot.domain.summary import build_summary

BOGOTA = ZoneInfo("America/Bogota")
FIXTURES = Path(__file__).parent / "fixtures"
PAGE = (FIXTURES / "trends_internal_2026-12-02.html").read_bytes()
BLOCK = re.compile(
    r"(AF_initDataCallback\(\{key: 'ds:0', hash: '\d+', data:)(.*?)(, sideChannel: \{\}\}\);)", re.S
)
RSS = (FIXTURES / "trends_rss_2026-12-02.xml").read_bytes()


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


class FakeGoogle:
    """Answers by address and counts every request."""

    def __init__(self, internal, rss):
        self.scripts = {
            google_trends.build_internal_request("CO").full_url: list(internal),
            google_trends.build_rss_request("CO").full_url: list(rss),
        }
        self.requested = []

    def __call__(self, request, timeout=None):
        self.requested.append(request.full_url)
        step = self.scripts[request.full_url].pop(0)
        if isinstance(step, Exception):
            raise step
        return FakeResponse(step)


def clock_at(day, hour=9):
    return lambda: datetime(2026, 12, day, hour, 0, tzinfo=BOGOTA)


def too_many_requests():
    return urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, 429, "Too Many", {}, None
    )


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")


def load(store, google, now):
    return get_day_trends(store, "CO", open_url=google, sleep=lambda seconds: None, now=now)


def test_first_call_of_the_day_queries_page_then_rss_and_returns_the_trends(store):
    google = FakeGoogle([PAGE], [RSS])

    result = load(store, google, clock_at(2)).trends

    assert google.requested == [
        google_trends.build_internal_request("CO").full_url,
        google_trends.build_rss_request("CO").full_url,
    ]
    assert len(result) == 126


def test_the_data_date_is_the_colombian_date_of_the_capture(store):
    result = load(store, FakeGoogle([PAGE], [RSS]), clock_at(2, hour=22))

    assert result.data_date == date(2026, 12, 2)


def test_later_calls_the_same_day_make_no_requests_and_return_the_same_trends(store):
    first = load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    second_google = FakeGoogle([], [])

    second = load(store, second_google, clock_at(2, hour=20))

    assert second_google.requested == []
    assert second == first


def test_after_a_429_later_calls_make_no_requests_and_use_the_old_capture(store):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    load(store, FakeGoogle([too_many_requests()], [too_many_requests()]), clock_at(3))
    again = FakeGoogle([], [])

    result = load(store, again, clock_at(3, hour=20))

    assert again.requested == []
    assert result.data_date == date(2026, 12, 2)
    assert len(result.trends) == 126


def test_a_failure_with_nothing_saved_returns_none(store):
    google = FakeGoogle([too_many_requests()], [too_many_requests()])

    assert load(store, google, clock_at(2)) is None


def test_a_page_with_a_changed_structure_logs_the_error_and_returns_none(store, caplog):
    google = FakeGoogle([b"<html>sin datos</html>"], [RSS])

    with caplog.at_level(logging.INFO):
        result = load(store, google, clock_at(2))

    assert result is None
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert any("ds:0" in message for message in warnings)


def test_it_logs_how_many_trends_have_no_category(store, caplog):
    with caplog.at_level(logging.INFO):
        load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))

    messages = [record.getMessage() for record in caplog.records]
    assert textos.UNCATEGORIZED.format(count=0) in messages


def page_without_categories(rows):
    """The real page with the category field of the given rows emptied."""
    html = PAGE.decode("utf-8")
    match = BLOCK.search(html)
    data = json.loads(match.group(2))
    for row in rows:
        data[1][row][10] = None
    replacement = match.group(1) + json.dumps(data) + match.group(3)
    return (html[: match.start()] + replacement + html[match.end() :]).encode("utf-8")


def test_the_uncategorized_count_matches_the_rows_that_lost_their_category(store, caplog):
    body = page_without_categories([0, 1, 2])

    with caplog.at_level(logging.INFO):
        result = load(store, FakeGoogle([body], [RSS]), clock_at(2))

    messages = [record.getMessage() for record in caplog.records]
    assert textos.UNCATEGORIZED.format(count=3) in messages
    missing = [trend for trend in result.trends if trend.category_ids is None]
    assert len(missing) == 3
    summary = build_summary(result.trends)
    assert summary.uncategorized == 3
    assert not {trend.term for trend in missing} & {trend.term for trend in summary.others}


BROKEN = b"<html>sin datos</html>"


def test_a_broken_page_today_falls_back_to_the_last_valid_capture(store, caplog):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    google = FakeGoogle([BROKEN], [RSS])

    with caplog.at_level(logging.INFO):
        result = load(store, google, clock_at(3))

    assert len(google.requested) == 2
    assert result.data_date == date(2026, 12, 2)
    assert len(result.trends) == 126
    messages = [record.getMessage() for record in caplog.records]
    assert textos.STRUCTURE_FALLBACK.format(date="2026-12-02") in messages


def test_the_fallback_skips_every_broken_capture_until_a_valid_one(store):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    load(store, FakeGoogle([BROKEN], [RSS]), clock_at(3))

    result = load(store, FakeGoogle([BROKEN], [RSS]), clock_at(4))

    assert result.data_date == date(2026, 12, 2)


def test_the_fallback_needs_no_extra_requests_on_later_calls(store):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    load(store, FakeGoogle([BROKEN], [RSS]), clock_at(3))
    again = FakeGoogle([], [])

    result = load(store, again, clock_at(3, hour=20))

    assert again.requested == []
    assert result.data_date == date(2026, 12, 2)


def test_when_every_saved_capture_is_broken_it_returns_none(store):
    load(store, FakeGoogle([BROKEN], [RSS]), clock_at(2))

    assert load(store, FakeGoogle([BROKEN], [RSS]), clock_at(3)) is None


def test_trends_with_a_headline_in_the_rss_carry_it_and_page_only_terms_do_not(store):
    result = load(store, FakeGoogle([PAGE], [RSS]), clock_at(2)).trends

    by_term = {trend.term: trend for trend in result}
    assert by_term["atlético nacional - santa fe"].headlines[0].source == "AS Colombia"
    assert by_term["once caldas - medellín"].headlines == ()


def test_when_the_rss_download_fails_the_trends_have_no_headlines(store, caplog):
    google = FakeGoogle([PAGE], [too_many_requests()])

    with caplog.at_level(logging.INFO):
        result = load(store, google, clock_at(2))

    assert len(result.trends) == 126
    assert all(trend.headlines == () for trend in result.trends)
    assert textos.HEADLINES_UNAVAILABLE in [r.getMessage() for r in caplog.records]
    assert google.requested == [
        google_trends.build_internal_request("CO").full_url,
        google_trends.build_rss_request("CO").full_url,
    ]


@pytest.mark.parametrize("body", [b"not xml at all", b"<rss><nochannel/></rss>"])
def test_when_the_rss_is_unreadable_the_trends_have_no_headlines(store, caplog, body):
    google = FakeGoogle([PAGE], [body])

    with caplog.at_level(logging.INFO):
        result = load(store, google, clock_at(2))

    assert len(result.trends) == 126
    assert all(trend.headlines == () for trend in result.trends)
    assert textos.HEADLINES_UNAVAILABLE in [r.getMessage() for r in caplog.records]
    assert len(google.requested) == 2


def first_headline_source(result):
    by_term = {trend.term: trend for trend in result.trends}
    return by_term["atlético nacional - santa fe"].headlines[0].source


def test_a_saved_rss_from_an_earlier_day_gives_no_headlines_to_todays_trends(store, caplog):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    google = FakeGoogle([PAGE], [too_many_requests()])

    with caplog.at_level(logging.INFO):
        result = load(store, google, clock_at(3))

    assert result.data_date == date(2026, 12, 3)
    assert all(trend.headlines == () for trend in result.trends)
    assert textos.HEADLINES_UNAVAILABLE in [r.getMessage() for r in caplog.records]


def test_headlines_come_only_from_the_rss_of_the_day_of_the_trends(store):
    load(store, FakeGoogle([PAGE], [RSS]), clock_at(2))
    fresh_rss = RSS.replace(b"AS Colombia", b"Otra Fuente")
    google = FakeGoogle([BROKEN], [fresh_rss])

    result = load(store, google, clock_at(3))

    assert result.data_date == date(2026, 12, 2)
    assert first_headline_source(result) == "AS Colombia"
