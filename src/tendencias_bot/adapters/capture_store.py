"""Guarda en SQLite las respuestas crudas de Google y el registro de consultas."""

import sqlite3
from pathlib import Path

SOURCE_INTERNAL = "trends_internal"
SOURCE_RSS = "trends_rss"
SOURCES = (SOURCE_INTERNAL, SOURCE_RSS)
DEFAULT_COUNTRY = "CO"  # país de las filas guardadas antes de la spec 006


def _table(source):
    if source not in SOURCES:
        raise ValueError(f"Fuente desconocida: {source}")
    return f"captures_{source}"


class CaptureStore:
    def __init__(self, db_path):
        self._connection = sqlite3.connect(db_path)
        with self._connection:
            for source in SOURCES:
                self._connection.execute(
                    f"CREATE TABLE IF NOT EXISTS {_table(source)} "
                    "(captured_at TEXT NOT NULL, day TEXT NOT NULL, body BLOB NOT NULL, "
                    f"country TEXT NOT NULL DEFAULT '{DEFAULT_COUNTRY}')"
                )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS query_log "
                "(day TEXT NOT NULL, source TEXT NOT NULL, "
                "http_requests INTEGER NOT NULL, outcome TEXT NOT NULL, "
                f"country TEXT NOT NULL DEFAULT '{DEFAULT_COUNTRY}')"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS answered_messages "
                "(day TEXT PRIMARY KEY, count INTEGER NOT NULL)"
            )
            for table in (*map(_table, SOURCES), "query_log"):
                self._add_country_column(table)

    def _add_country_column(self, table):
        """Las bases creadas antes de la spec 006 no tienen país: sus filas quedan como CO."""
        names = [row[1] for row in self._connection.execute(f"PRAGMA table_info({table})")]
        if "country" not in names:
            self._connection.execute(
                f"ALTER TABLE {table} ADD COLUMN country TEXT NOT NULL DEFAULT '{DEFAULT_COUNTRY}'"
            )

    def close(self):
        self._connection.close()

    def count_answer(self, day):
        """Suma un mensaje respondido al día y devuelve el total del día."""
        with self._connection:
            self._connection.execute(
                "INSERT INTO answered_messages (day, count) VALUES (?, 1) "
                "ON CONFLICT(day) DO UPDATE SET count = count + 1",
                (day,),
            )
        return self._connection.execute(
            "SELECT count FROM answered_messages WHERE day = ?", (day,)
        ).fetchone()[0]

    def save(self, source, day, captured_at, body, country):
        with self._connection:
            self._insert_capture(source, day, captured_at, body, country)

    def record_capture(self, source, day, captured_at, body, http_requests, country):
        """Guarda la respuesta y anota la consulta "ok" juntas: o quedan las dos o ninguna."""
        with self._connection:
            self._insert_capture(source, day, captured_at, body, country)
            self._insert_query(day, source, http_requests, "ok", country)

    def _insert_capture(self, source, day, captured_at, body, country):
        self._connection.execute(
            f"INSERT INTO {_table(source)} (captured_at, day, body, country) VALUES (?, ?, ?, ?)",
            (captured_at, day, body, country),
        )

    def _insert_query(self, day, source, http_requests, outcome, country):
        self._connection.execute(
            "INSERT INTO query_log (day, source, http_requests, outcome, country) "
            "VALUES (?, ?, ?, ?, ?)",
            (day, source, http_requests, outcome, country),
        )

    def latest(self, source, country):
        """Devuelve (cuerpo, fecha y hora de captura) de la más reciente del país, o None."""
        row = self._connection.execute(
            f"SELECT body, captured_at FROM {_table(source)} WHERE country = ? "
            "ORDER BY rowid DESC LIMIT 1",
            (country,),
        ).fetchone()
        return None if row is None else (row[0], row[1])

    def captures(self, source, country):
        """Entrega (cuerpo, fecha y hora de captura) del país, de la más reciente a la más antigua.

        Las lee de una en una para no cargar en memoria todas las capturas.
        """
        cursor = self._connection.execute(
            f"SELECT body, captured_at FROM {_table(source)} WHERE country = ? ORDER BY rowid DESC",
            (country,),
        )
        yield from cursor

    def log_query(self, day, source, http_requests, outcome, country):
        with self._connection:
            self._insert_query(day, source, http_requests, outcome, country)

    def queried_today(self, source, day, country):
        row = self._connection.execute(
            "SELECT 1 FROM query_log WHERE day = ? AND source = ? AND country = ? LIMIT 1",
            (day, source, country),
        ).fetchone()
        return row is not None

    def day_totals(self, day):
        """Devuelve (consultas, peticiones HTTP) del día, sumando todos los países."""
        return self._connection.execute(
            "SELECT COUNT(*), COALESCE(SUM(http_requests), 0) FROM query_log WHERE day = ?",
            (day,),
        ).fetchone()

    def export_fixture(self, source, dest_dir, country):
        """Copia la última captura del país a <dest_dir>/<fuente>_<PAÍS>_<AAAA-MM-DD>.txt."""
        found = self.latest(source, country)
        if found is None:
            raise LookupError(f"No hay capturas guardadas de {source} para {country}")
        body, captured_at = found
        Path(dest_dir).mkdir(parents=True, exist_ok=True)
        path = Path(dest_dir) / f"{source}_{country}_{captured_at[:10]}.txt"
        path.write_bytes(body)
        return path
