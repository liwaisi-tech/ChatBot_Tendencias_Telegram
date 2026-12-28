import sqlite3

import pytest

from tendencias_bot.adapters.capture_store import (
    SOURCE_INTERNAL,
    SOURCE_RSS,
    CaptureStore,
)

MORNING = "2026-12-02T08:30:00-05:00"
EVENING = "2026-12-02T20:15:00-05:00"
DAY = "2026-12-02"
OLD_TABLES = ("captures_trends_internal", "captures_trends_rss")


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "tendencias.db"


@pytest.fixture
def store(db_path):
    return CaptureStore(db_path)


def build_old_database(db_path):
    """Crea una base como la de antes de la spec 006: sin la columna country."""
    with sqlite3.connect(db_path) as connection:
        for table in OLD_TABLES:
            connection.execute(
                f"CREATE TABLE {table} (captured_at TEXT NOT NULL, day TEXT NOT NULL, "
                "body BLOB NOT NULL)"
            )
            connection.execute(f"INSERT INTO {table} VALUES (?, ?, ?)", (MORNING, DAY, b"old"))
        connection.execute(
            "CREATE TABLE query_log (day TEXT NOT NULL, source TEXT NOT NULL, "
            "http_requests INTEGER NOT NULL, outcome TEXT NOT NULL)"
        )
        connection.execute(
            "INSERT INTO query_log VALUES (?, ?, ?, ?)", (DAY, "trends_rss", 2, "ok")
        )
        connection.execute(
            "CREATE TABLE answered_messages (day TEXT PRIMARY KEY, count INTEGER NOT NULL)"
        )


def columns(db_path, table):
    with sqlite3.connect(db_path) as connection:
        return [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]


def test_latest_and_captures_only_see_the_captures_of_their_country(store):
    store.save(SOURCE_INTERNAL, DAY, MORNING, b"co body", "CO")
    store.save(SOURCE_INTERNAL, DAY, EVENING, b"pe body", "PE")

    assert store.latest(SOURCE_INTERNAL, "CO") == (b"co body", MORNING)
    assert store.latest(SOURCE_INTERNAL, "PE") == (b"pe body", EVENING)
    assert store.latest(SOURCE_INTERNAL, "CL") is None
    assert list(store.captures(SOURCE_INTERNAL, "CO")) == [(b"co body", MORNING)]
    assert list(store.captures(SOURCE_INTERNAL, "PE")) == [(b"pe body", EVENING)]


def test_record_capture_saves_and_logs_for_its_country_only(store):
    store.record_capture(SOURCE_RSS, DAY, MORNING, b"pe rss", 1, "PE")

    assert store.latest(SOURCE_RSS, "PE") == (b"pe rss", MORNING)
    assert store.latest(SOURCE_RSS, "CO") is None
    assert store.queried_today(SOURCE_RSS, DAY, "PE") is True
    assert store.queried_today(SOURCE_RSS, DAY, "CO") is False


def test_a_logged_query_only_counts_for_its_country(store):
    store.log_query(DAY, SOURCE_INTERNAL, 1, "rate_limited", "PE")

    assert store.queried_today(SOURCE_INTERNAL, DAY, "PE") is True
    assert store.queried_today(SOURCE_INTERNAL, DAY, "CO") is False


def test_day_totals_add_up_the_queries_of_every_country(store):
    store.log_query(DAY, SOURCE_INTERNAL, 1, "ok", "CO")
    store.log_query(DAY, SOURCE_RSS, 1, "ok", "CO")
    store.log_query(DAY, SOURCE_INTERNAL, 2, "ok", "PE")
    store.log_query(DAY, SOURCE_RSS, 1, "ok", "PE")

    assert store.day_totals(DAY) == (4, 5)


def test_export_fixture_puts_the_country_in_the_file_name(store, tmp_path):
    store.save(SOURCE_INTERNAL, DAY, MORNING, b"co body", "CO")
    store.save(SOURCE_INTERNAL, DAY, EVENING, b"pe body", "PE")

    path = store.export_fixture(SOURCE_INTERNAL, tmp_path, "PE")

    assert path.name == "trends_internal_PE_2026-12-02.txt"
    assert path.read_bytes() == b"pe body"


def test_export_fixture_without_data_for_that_country_raises_a_clear_error(store, tmp_path):
    store.save(SOURCE_RSS, DAY, MORNING, b"co rss", "CO")

    with pytest.raises(LookupError):
        store.export_fixture(SOURCE_RSS, tmp_path, "PE")


def test_an_old_database_gets_the_country_column_in_its_three_tables(db_path):
    build_old_database(db_path)

    CaptureStore(db_path).close()

    for table in (*OLD_TABLES, "query_log"):
        assert "country" in columns(db_path, table)
    assert "country" not in columns(db_path, "answered_messages")


def test_the_rows_of_an_old_database_count_as_colombia(db_path):
    build_old_database(db_path)

    store = CaptureStore(db_path)

    assert store.latest(SOURCE_INTERNAL, "CO") == (b"old", MORNING)
    assert store.latest(SOURCE_RSS, "CO") == (b"old", MORNING)
    assert store.queried_today(SOURCE_RSS, DAY, "CO") is True
    assert store.day_totals(DAY) == (1, 2)


def test_the_rows_of_an_old_database_are_not_peruvian(db_path):
    build_old_database(db_path)

    store = CaptureStore(db_path)

    assert store.latest(SOURCE_INTERNAL, "PE") is None
    assert list(store.captures(SOURCE_RSS, "PE")) == []
    assert store.queried_today(SOURCE_RSS, DAY, "PE") is False


def test_opening_an_old_database_twice_keeps_the_rows_and_does_not_fail(db_path):
    build_old_database(db_path)
    CaptureStore(db_path).close()

    store = CaptureStore(db_path)

    assert store.latest(SOURCE_INTERNAL, "CO") == (b"old", MORNING)
    assert store.day_totals(DAY) == (1, 2)


def test_a_new_database_opened_twice_does_not_fail(db_path):
    CaptureStore(db_path).close()

    CaptureStore(db_path).close()

    assert "country" in columns(db_path, "query_log")


@pytest.mark.parametrize("table", (*OLD_TABLES, "query_log"))
def test_a_new_database_has_a_country_column_without_a_default(db_path, table):
    CaptureStore(db_path).close()

    with sqlite3.connect(db_path) as connection:
        info = {row[1]: row for row in connection.execute(f"PRAGMA table_info({table})")}

    assert info["country"][3] == 1  # NOT NULL
    assert info["country"][4] is None  # sin valor por defecto


def test_a_row_written_without_country_is_rejected_in_a_new_database(db_path):
    CaptureStore(db_path).close()

    with sqlite3.connect(db_path) as connection, pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO captures_trends_rss (captured_at, day, body) VALUES (?, ?, ?)",
            (MORNING, DAY, b"x"),
        )
