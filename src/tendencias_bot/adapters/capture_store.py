"""Guarda en SQLite las respuestas crudas de Google y el registro de consultas."""

import sqlite3
from pathlib import Path

SOURCE_INTERNAL = "trends_internal"
SOURCE_RSS = "trends_rss"
SOURCES = (SOURCE_INTERNAL, SOURCE_RSS)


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
                    "(captured_at TEXT NOT NULL, day TEXT NOT NULL, body BLOB NOT NULL)"
                )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS query_log "
                "(day TEXT NOT NULL, source TEXT NOT NULL, "
                "http_requests INTEGER NOT NULL, outcome TEXT NOT NULL)"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS answered_messages "
                "(day TEXT PRIMARY KEY, count INTEGER NOT NULL)"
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

    def save(self, source, day, captured_at, body):
        with self._connection:
            self._insert_capture(source, day, captured_at, body)

    def record_capture(self, source, day, captured_at, body, http_requests):
        """Guarda la respuesta y anota la consulta "ok" juntas: o quedan las dos o ninguna."""
        with self._connection:
            self._insert_capture(source, day, captured_at, body)
            self._insert_query(day, source, http_requests, "ok")

    def _insert_capture(self, source, day, captured_at, body):
        self._connection.execute(
            f"INSERT INTO {_table(source)} (captured_at, day, body) VALUES (?, ?, ?)",
            (captured_at, day, body),
        )

    def _insert_query(self, day, source, http_requests, outcome):
        self._connection.execute(
            "INSERT INTO query_log (day, source, http_requests, outcome) VALUES (?, ?, ?, ?)",
            (day, source, http_requests, outcome),
        )

    def latest(self, source):
        """Devuelve (cuerpo, fecha y hora de captura) de la más reciente, o None."""
        row = self._connection.execute(
            f"SELECT body, captured_at FROM {_table(source)} ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        return None if row is None else (row[0], row[1])

    def captures(self, source):
        """Entrega (cuerpo, fecha y hora de captura) de la más reciente a la más antigua.

        Las lee de una en una para no cargar en memoria todas las capturas.
        """
        cursor = self._connection.execute(
            f"SELECT body, captured_at FROM {_table(source)} ORDER BY rowid DESC"
        )
        yield from cursor

    def log_query(self, day, source, http_requests, outcome):
        with self._connection:
            self._insert_query(day, source, http_requests, outcome)

    def queried_today(self, source, day):
        row = self._connection.execute(
            "SELECT 1 FROM query_log WHERE day = ? AND source = ? LIMIT 1", (day, source)
        ).fetchone()
        return row is not None

    def day_totals(self, day):
        """Devuelve (consultas, peticiones HTTP) del día."""
        return self._connection.execute(
            "SELECT COUNT(*), COALESCE(SUM(http_requests), 0) FROM query_log WHERE day = ?",
            (day,),
        ).fetchone()

    def export_fixture(self, source, dest_dir):
        """Copia la última captura a <dest_dir>/<fuente>_<AAAA-MM-DD>.txt."""
        found = self.latest(source)
        if found is None:
            raise LookupError(f"No hay capturas guardadas de {source}")
        body, captured_at = found
        Path(dest_dir).mkdir(parents=True, exist_ok=True)
        path = Path(dest_dir) / f"{source}_{captured_at[:10]}.txt"
        path.write_bytes(body)
        return path
