import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.day_trends import get_day_trends

BOGOTA = ZoneInfo("America/Bogota")
FIXTURES = Path(__file__).parent / "fixtures"
PAGE = (FIXTURES / "trends_internal_CO_2026-12-27.html").read_bytes()
RSS = (FIXTURES / "trends_rss_CO_2026-12-27.xml").read_bytes()
MORNING = "2026-12-27T08:00:00-05:00"
DAY = "2026-12-27"


def build_old_database_with_todays_captures(db_path):
    """Base de antes de la spec 006 (sin country) con las capturas reales de hoy."""
    with sqlite3.connect(db_path) as connection:
        for table, body in (("captures_trends_internal", PAGE), ("captures_trends_rss", RSS)):
            connection.execute(
                f"CREATE TABLE {table} (captured_at TEXT NOT NULL, day TEXT NOT NULL, "
                "body BLOB NOT NULL)"
            )
            connection.execute(f"INSERT INTO {table} VALUES (?, ?, ?)", (MORNING, DAY, body))
        connection.execute(
            "CREATE TABLE query_log (day TEXT NOT NULL, source TEXT NOT NULL, "
            "http_requests INTEGER NOT NULL, outcome TEXT NOT NULL)"
        )
        for source in ("trends_internal", "trends_rss"):
            connection.execute("INSERT INTO query_log VALUES (?, ?, 1, 'ok')", (DAY, source))
        connection.execute(
            "CREATE TABLE answered_messages (day TEXT PRIMARY KEY, count INTEGER NOT NULL)"
        )


def test_an_old_database_with_todays_captures_serves_colombia_without_asking_google(tmp_path):
    db_path = tmp_path / "tendencias.db"
    build_old_database_with_todays_captures(db_path)
    requested = []

    def no_network(request, timeout=None):
        requested.append(request.full_url)
        raise AssertionError("No debe consultar a Google")

    result = get_day_trends(
        CaptureStore(db_path),
        "CO",
        open_url=no_network,
        sleep=lambda seconds: None,
        now=lambda: datetime(2026, 12, 27, 15, 0, tzinfo=BOGOTA),
    )

    assert requested == []
    expected = {trend.term for trend in google_trends.parse_trending_page(PAGE)}
    assert {trend.term for trend in result.trends} == expected
