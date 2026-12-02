import sqlite3

import pytest

from tendencias_bot.adapters.capture_store import (
    SOURCE_INTERNAL,
    SOURCE_RSS,
    CaptureStore,
)

MORNING = "2026-12-02T08:30:00-05:00"
EVENING = "2026-12-02T20:15:00-05:00"
NEXT_DAY = "2026-12-03T09:00:00-05:00"


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "tendencias.db"


@pytest.fixture
def store(db_path):
    return CaptureStore(db_path)


def rows(db_path, table):
    with sqlite3.connect(db_path) as connection:
        return connection.execute(f"SELECT captured_at, day, body FROM {table}").fetchall()


def test_save_goes_to_the_table_of_its_source_with_date_and_time(store, db_path):
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"internal body")

    assert rows(db_path, "captures_trends_internal") == [(MORNING, "2026-12-02", b"internal body")]
    assert rows(db_path, "captures_trends_rss") == []


def test_save_keeps_the_raw_body_of_the_rss_source_in_its_own_table(store, db_path):
    store.save(SOURCE_RSS, "2026-12-02", MORNING, b"<rss>raw</rss>")

    assert rows(db_path, "captures_trends_rss") == [(MORNING, "2026-12-02", b"<rss>raw</rss>")]
    assert rows(db_path, "captures_trends_internal") == []


def test_latest_returns_the_most_recent_body_with_its_date(store):
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"old")
    store.save(SOURCE_INTERNAL, "2026-12-03", NEXT_DAY, b"new")

    assert store.latest(SOURCE_INTERNAL) == (b"new", NEXT_DAY)


def test_latest_is_none_when_nothing_was_saved(store):
    assert store.latest(SOURCE_RSS) is None


def test_data_survives_opening_the_store_again(db_path):
    CaptureStore(db_path).save(SOURCE_RSS, "2026-12-02", MORNING, b"kept")

    assert CaptureStore(db_path).latest(SOURCE_RSS) == (b"kept", MORNING)


def test_queried_today_is_false_until_a_query_is_logged(store):
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02") is False

    store.log_query("2026-12-02", SOURCE_INTERNAL, 1, "ok")

    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02") is True
    assert store.queried_today(SOURCE_RSS, "2026-12-02") is False
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-03") is False


@pytest.mark.parametrize("outcome", ["ok", "failed", "rate_limited"])
def test_queried_today_counts_any_outcome(store, outcome):
    store.log_query("2026-12-02", SOURCE_RSS, 1, outcome)

    assert store.queried_today(SOURCE_RSS, "2026-12-02") is True


def test_day_totals_separate_queries_from_http_requests(store):
    store.log_query("2026-12-02", SOURCE_INTERNAL, 3, "ok")
    store.log_query("2026-12-02", SOURCE_RSS, 1, "ok")
    store.log_query("2026-12-03", SOURCE_RSS, 1, "ok")

    assert store.day_totals("2026-12-02") == (2, 4)
    assert store.day_totals("2026-12-04") == (0, 0)


def test_export_fixture_writes_the_latest_body_with_the_date_in_the_name(store, tmp_path):
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"old")
    store.save(SOURCE_INTERNAL, "2026-12-02", EVENING, b"latest body")
    dest = tmp_path / "fixtures"
    dest.mkdir()

    path = store.export_fixture(SOURCE_INTERNAL, dest)

    assert path.name == "trends_internal_2026-12-02.txt"
    assert path.parent == dest
    assert path.read_bytes() == b"latest body"


def test_export_fixture_without_data_raises_a_clear_error(store, tmp_path):
    with pytest.raises(LookupError):
        store.export_fixture(SOURCE_RSS, tmp_path)
