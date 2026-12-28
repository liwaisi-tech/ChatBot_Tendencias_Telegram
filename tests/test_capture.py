import http.client
import logging
import sqlite3
import urllib.error
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from tendencias_bot import capture as capture_module
from tendencias_bot import textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import SOURCE_INTERNAL, SOURCE_RSS, CaptureStore
from tendencias_bot.capture import run_capture

BOGOTA = ZoneInfo("America/Bogota")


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
    """Answers by address. Each address has a script of bodies or errors."""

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


def clock_at(year, month, day, hour=9):
    return lambda: datetime(year, month, day, hour, 0, tzinfo=BOGOTA)


def network_error():
    return urllib.error.URLError("sin conexion")


def too_many_requests():
    return urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, 429, "Too Many", {}, None
    )


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")


def capture(store, google, now):
    return run_capture(store, "CO", open_url=google, sleep=lambda seconds: None, now=now)


def test_first_run_saves_both_sources_internal_first_then_rss(store):
    google = FakeGoogle([b"internal body"], [b"rss body"])

    result = capture(store, google, clock_at(2026, 12, 2))

    assert google.requested == [
        google_trends.build_internal_request("CO").full_url,
        google_trends.build_rss_request("CO").full_url,
    ]
    assert result == {SOURCE_INTERNAL: b"internal body", SOURCE_RSS: b"rss body"}
    assert store.latest(SOURCE_INTERNAL, "CO")[0] == b"internal body"
    assert store.latest(SOURCE_RSS, "CO")[0] == b"rss body"


def test_captured_at_uses_colombia_time(store):
    capture(store, FakeGoogle([b"i"], [b"r"]), clock_at(2026, 12, 2, hour=9))

    assert store.latest(SOURCE_INTERNAL, "CO")[1].endswith("-05:00")


def test_second_run_the_same_day_makes_no_requests_and_logs_two_queries(store, caplog):
    capture(store, FakeGoogle([b"internal body"], [b"rss body"]), clock_at(2026, 12, 2))
    second = FakeGoogle([], [])

    with caplog.at_level(logging.INFO):
        result = capture(store, second, clock_at(2026, 12, 2, hour=18))

    assert second.requested == []
    assert result == {SOURCE_INTERNAL: b"internal body", SOURCE_RSS: b"rss body"}
    expected = textos.DAY_SUMMARY.format(day="2026-12-02", queries=2, requests=2)
    assert caplog.records[-1].getMessage() == expected


def test_log_reports_queries_and_http_requests_separately(store, caplog):
    google = FakeGoogle([network_error(), network_error(), b"i"], [b"r"])

    with caplog.at_level(logging.INFO):
        capture(store, google, clock_at(2026, 12, 2))

    assert len(google.requested) == 4
    assert store.day_totals("2026-12-02") == (2, 4)
    expected = textos.DAY_SUMMARY.format(day="2026-12-02", queries=2, requests=4)
    assert caplog.records[-1].getMessage() == expected


def test_a_new_day_queries_again(store):
    capture(store, FakeGoogle([b"i1"], [b"r1"]), clock_at(2026, 12, 2))
    next_day = FakeGoogle([b"i2"], [b"r2"])

    result = capture(store, next_day, clock_at(2026, 12, 3))

    assert len(next_day.requested) == 2
    assert result[SOURCE_INTERNAL] == b"i2"


def test_the_day_is_the_colombian_date_not_the_utc_date(store):
    late_night = lambda: datetime(2026, 12, 2, 22, 30, tzinfo=BOGOTA)  # noqa: E731
    capture(store, FakeGoogle([b"i"], [b"r"]), late_night)
    after_midnight_utc = FakeGoogle([], [])

    capture(store, after_midnight_utc, lambda: datetime(2026, 12, 2, 23, 59, tzinfo=BOGOTA))

    assert after_midnight_utc.requested == []


def test_429_on_internal_is_not_retried_and_rss_is_still_downloaded(store):
    google = FakeGoogle([too_many_requests()], [b"rss body"])

    result = capture(store, google, clock_at(2026, 12, 2))

    assert google.requested == [
        google_trends.build_internal_request("CO").full_url,
        google_trends.build_rss_request("CO").full_url,
    ]
    assert result[SOURCE_RSS] == b"rss body"
    assert result[SOURCE_INTERNAL] is None
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02", "CO") is True


def test_a_failed_source_is_not_queried_again_the_same_day(store):
    capture(store, FakeGoogle([too_many_requests()], [b"rss body"]), clock_at(2026, 12, 2))
    again = FakeGoogle([], [])

    capture(store, again, clock_at(2026, 12, 2, hour=20))

    assert again.requested == []


def test_failure_uses_the_latest_saved_capture_and_logs_its_date(store, caplog):
    capture(store, FakeGoogle([b"old internal"], [b"old rss"]), clock_at(2026, 12, 2))
    failing = FakeGoogle([network_error()] * 3, [too_many_requests()])

    with caplog.at_level(logging.INFO):
        result = capture(store, failing, clock_at(2026, 12, 3))

    assert result == {SOURCE_INTERNAL: b"old internal", SOURCE_RSS: b"old rss"}
    messages = " ".join(record.getMessage() for record in caplog.records)
    assert "2026-12-02" in messages


def http_error(code):
    return urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, code, "Error", {}, None
    )


def logged_outcomes(tmp_path):
    with sqlite3.connect(tmp_path / "tendencias.db") as connection:
        return connection.execute("SELECT source, outcome FROM query_log").fetchall()


@pytest.mark.parametrize(
    "errors",
    [[ValueError("raro")], [http.client.RemoteDisconnected("cerrada")] * 3],
    ids=["ValueError", "RemoteDisconnected"],
)
def test_an_unexpected_download_error_does_not_crash_the_capture(store, tmp_path, errors):
    capture(store, FakeGoogle([b"old internal"], [b"old rss"]), clock_at(2026, 12, 2))
    failing = FakeGoogle(errors, [b"new rss"])

    result = capture(store, failing, clock_at(2026, 12, 3))

    assert result == {SOURCE_INTERNAL: b"old internal", SOURCE_RSS: b"new rss"}
    assert (SOURCE_INTERNAL, "failed") in logged_outcomes(tmp_path)
    assert (SOURCE_RSS, "ok") in logged_outcomes(tmp_path)


def test_after_an_unexpected_error_internal_is_not_queried_again_that_day(store):
    capture(store, FakeGoogle([ValueError("raro")], [b"rss body"]), clock_at(2026, 12, 3))
    again = FakeGoogle([], [])

    capture(store, again, clock_at(2026, 12, 3, hour=20))

    assert again.requested == []


def test_a_403_is_logged_as_one_real_request(store):
    capture(store, FakeGoogle([http_error(403)], [b"rss body"]), clock_at(2026, 12, 2))

    assert store.day_totals("2026-12-02") == (2, 2)


def test_a_500_then_429_is_logged_as_two_real_requests(store):
    capture(
        store, FakeGoogle([http_error(500), too_many_requests()], [b"rss"]), clock_at(2026, 12, 2)
    )

    assert store.day_totals("2026-12-02") == (2, 3)


def test_a_successful_capture_leaves_the_body_and_the_query_log_together(store, tmp_path):
    capture(store, FakeGoogle([b"internal body"], [b"rss body"]), clock_at(2026, 12, 2))

    assert store.latest(SOURCE_INTERNAL, "CO")[0] == b"internal body"
    assert store.latest(SOURCE_RSS, "CO")[0] == b"rss body"
    assert logged_outcomes(tmp_path) == [(SOURCE_INTERNAL, "ok"), (SOURCE_RSS, "ok")]
    assert store.day_totals("2026-12-02") == (2, 2)


def test_the_day_summary_says_pedidos_a_google(store, caplog):
    with caplog.at_level(logging.INFO):
        capture(store, FakeGoogle([b"i"], [b"r"]), clock_at(2026, 12, 2))

    assert "pedidos a Google" in caplog.records[-1].getMessage()


def test_database_and_fixtures_paths_are_anchored_at_the_repo_root():
    root = Path(__file__).resolve().parents[1]

    assert capture_module.DB_PATH == root / "data" / "tendencias.db"
    assert capture_module.FIXTURES_DIR == root / "tests" / "fixtures"


def test_the_fallback_log_shows_a_readable_date_and_time(store, caplog):
    capture(store, FakeGoogle([b"old internal"], [b"old rss"]), clock_at(2026, 12, 2, hour=9))
    failing = FakeGoogle([http_error(403)], [too_many_requests()])

    with caplog.at_level(logging.INFO):
        capture(store, failing, clock_at(2026, 12, 3))

    messages = " ".join(record.getMessage() for record in caplog.records)
    assert "2026-12-02 09:00" in messages
    assert "T09:00:00-05:00" not in messages


FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"


def test_the_log_reports_the_coverage_of_the_real_page(store, caplog):
    google = FakeGoogle([FIXTURE.read_bytes()], [b"r"])

    with caplog.at_level(logging.INFO):
        capture(store, google, clock_at(2026, 12, 2))

    messages = [record.getMessage() for record in caplog.records]
    coverage = [message for message in messages if message.startswith("Cobertura")]
    assert len(coverage) == 1
    assert "121 de 126" in coverage[0]
    assert "Sin categoría: 0" in coverage[0]


def test_a_page_without_the_data_block_logs_a_warning_and_does_not_crash(store, caplog):
    google = FakeGoogle([b"<html>sin datos</html>"], [b"r"])

    with caplog.at_level(logging.INFO):
        result = capture(store, google, clock_at(2026, 12, 2))

    assert result[SOURCE_INTERNAL] == b"<html>sin datos</html>"
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert any("ds:0" in message for message in warnings)
