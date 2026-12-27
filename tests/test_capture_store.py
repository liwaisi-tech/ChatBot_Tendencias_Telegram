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
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"internal body", "CO")

    assert rows(db_path, "captures_trends_internal") == [(MORNING, "2026-12-02", b"internal body")]
    assert rows(db_path, "captures_trends_rss") == []


def test_save_keeps_the_raw_body_of_the_rss_source_in_its_own_table(store, db_path):
    store.save(SOURCE_RSS, "2026-12-02", MORNING, b"<rss>raw</rss>", "CO")

    assert rows(db_path, "captures_trends_rss") == [(MORNING, "2026-12-02", b"<rss>raw</rss>")]
    assert rows(db_path, "captures_trends_internal") == []


def test_latest_returns_the_most_recent_body_with_its_date(store):
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"old", "CO")
    store.save(SOURCE_INTERNAL, "2026-12-03", NEXT_DAY, b"new", "CO")

    assert store.latest(SOURCE_INTERNAL, "CO") == (b"new", NEXT_DAY)


def test_latest_is_none_when_nothing_was_saved(store):
    assert store.latest(SOURCE_RSS, "CO") is None


def test_data_survives_opening_the_store_again(db_path):
    CaptureStore(db_path).save(SOURCE_RSS, "2026-12-02", MORNING, b"kept", "CO")

    assert CaptureStore(db_path).latest(SOURCE_RSS, "CO") == (b"kept", MORNING)


def test_queried_today_is_false_until_a_query_is_logged(store):
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02", "CO") is False

    store.log_query("2026-12-02", SOURCE_INTERNAL, 1, "ok", "CO")

    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02", "CO") is True
    assert store.queried_today(SOURCE_RSS, "2026-12-02", "CO") is False
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-03", "CO") is False


@pytest.mark.parametrize("outcome", ["ok", "failed", "rate_limited"])
def test_queried_today_counts_any_outcome(store, outcome):
    store.log_query("2026-12-02", SOURCE_RSS, 1, outcome, "CO")

    assert store.queried_today(SOURCE_RSS, "2026-12-02", "CO") is True


def test_day_totals_separate_queries_from_http_requests(store):
    store.log_query("2026-12-02", SOURCE_INTERNAL, 3, "ok", "CO")
    store.log_query("2026-12-02", SOURCE_RSS, 1, "ok", "CO")
    store.log_query("2026-12-03", SOURCE_RSS, 1, "ok", "CO")

    assert store.day_totals("2026-12-02") == (2, 4)
    assert store.day_totals("2026-12-04") == (0, 0)


def test_export_fixture_writes_the_latest_body_with_the_date_in_the_name(store, tmp_path):
    store.save(SOURCE_INTERNAL, "2026-12-02", MORNING, b"old", "CO")
    store.save(SOURCE_INTERNAL, "2026-12-02", EVENING, b"latest body", "CO")
    dest = tmp_path / "fixtures"
    dest.mkdir()

    path = store.export_fixture(SOURCE_INTERNAL, dest, "CO")

    assert path.name == "trends_internal_CO_2026-12-02.txt"
    assert path.parent == dest
    assert path.read_bytes() == b"latest body"


def test_export_fixture_without_data_raises_a_clear_error(store, tmp_path):
    with pytest.raises(LookupError):
        store.export_fixture(SOURCE_RSS, tmp_path, "CO")


def test_export_fixture_creates_the_destination_folder_when_missing(store, tmp_path):
    store.save(SOURCE_RSS, "2026-12-02", MORNING, b"rss body", "CO")
    dest = tmp_path / "does" / "not" / "exist"

    path = store.export_fixture(SOURCE_RSS, dest, "CO")

    assert path == dest / "trends_rss_CO_2026-12-02.txt"
    assert path.read_bytes() == b"rss body"


def test_latest_is_the_last_inserted_even_if_its_time_text_sorts_first(store):
    store.save(SOURCE_INTERNAL, "2026-12-02", "2026-12-02T08:00:00.500000-05:00", b"first", "CO")
    store.save(SOURCE_INTERNAL, "2026-12-02", "2026-12-02T08:00:00-05:00", b"second", "CO")

    assert store.latest(SOURCE_INTERNAL, "CO") == (b"second", "2026-12-02T08:00:00-05:00")


def test_close_releases_the_connection_and_keeps_the_data(store, db_path):
    store.save(SOURCE_RSS, "2026-12-02", MORNING, b"kept", "CO")

    store.close()

    with pytest.raises(sqlite3.ProgrammingError):
        store.latest(SOURCE_RSS, "CO")
    assert CaptureStore(db_path).latest(SOURCE_RSS, "CO") == (b"kept", MORNING)


def test_record_capture_saves_the_body_and_logs_the_query_together(store, db_path):
    store.record_capture(SOURCE_INTERNAL, "2026-12-02", MORNING, b"body", 3, "CO")

    assert rows(db_path, "captures_trends_internal") == [(MORNING, "2026-12-02", b"body")]
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02", "CO") is True
    assert store.day_totals("2026-12-02") == (1, 3)


def test_record_capture_leaves_nothing_behind_if_it_fails_halfway(store, db_path):
    with pytest.raises(sqlite3.Error):
        store.record_capture(SOURCE_INTERNAL, "2026-12-02", MORNING, b"body", None, "CO")

    assert rows(db_path, "captures_trends_internal") == []
    assert store.queried_today(SOURCE_INTERNAL, "2026-12-02", "CO") is False


def test_count_answer_adds_one_per_call_and_returns_the_day_total(store):
    assert store.count_answer("2026-12-02") == 1
    assert store.count_answer("2026-12-02") == 2
    assert store.count_answer("2026-12-02") == 3


def test_count_answer_keeps_each_day_separate(store):
    store.count_answer("2026-12-02")
    store.count_answer("2026-12-02")

    assert store.count_answer("2026-12-03") == 1
    assert store.count_answer("2026-12-02") == 3


def test_count_answer_survives_closing_and_reopening_the_database(store, db_path):
    store.count_answer("2026-12-02")
    store.count_answer("2026-12-02")
    store.close()

    assert CaptureStore(db_path).count_answer("2026-12-02") == 3
