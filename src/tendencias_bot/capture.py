"""Captura cruda del día: descarga cada fuente una vez y la guarda en SQLite."""

import argparse
import logging
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from tendencias_bot import textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import SOURCE_INTERNAL, SOURCE_RSS, CaptureStore
from tendencias_bot.domain.categories import measure_coverage

BOGOTA = ZoneInfo("America/Bogota")
REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "data" / "tendencias.db"
FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"

logger = logging.getLogger(__name__)


def _name(source):
    return textos.SOURCE_NAMES[source]


def _saved_body(store, source):
    """Devuelve la última respuesta guardada (o None) e informa su fecha."""
    saved = store.latest(source)
    if saved is None:
        logger.warning(textos.NOTHING_SAVED.format(source=_name(source)))
        return None
    body, captured_at = saved
    readable = datetime.fromisoformat(captured_at).astimezone(BOGOTA).strftime("%Y-%m-%d %H:%M")
    logger.info(textos.USING_SAVED.format(source=_name(source), date=readable))
    return body


def _capture_source(store, source, request, day, captured_at, open_url, sleep):
    if store.queried_today(source, day):
        logger.info(textos.ALREADY_QUERIED.format(source=_name(source)))
        return _saved_body(store, source)
    try:
        body, requests = google_trends.download(request, open_url=open_url, sleep=sleep)
    except google_trends.RateLimited as error:
        return _failed(store, source, day, "rate_limited", error.attempts, textos.RATE_LIMITED)
    except Exception as error:  # un fallo inesperado no debe tumbar la captura
        requests = getattr(error, "attempts", 1)
        return _failed(store, source, day, "failed", requests, textos.DOWNLOAD_FAILED)
    store.record_capture(source, day, captured_at, body, requests)
    logger.info(textos.DOWNLOADED.format(source=_name(source), requests=requests))
    return body


def _failed(store, source, day, outcome, requests, message):
    store.log_query(day, source, requests, outcome)
    logger.warning(message.format(source=_name(source), requests=requests))
    return _saved_body(store, source)


def _log_coverage(body, day):
    """Mide la cobertura con lo ya descargado, sin pedir nada más a Google."""
    try:
        coverage = measure_coverage(google_trends.parse_trending_page(body))
    except google_trends.StructureChanged as error:
        logger.warning(textos.STRUCTURE_CHANGED.format(error=error))
        return
    percent = f"{coverage.percent:.1f}".replace(".", ",")
    logger.info(
        textos.COVERAGE.format(
            day=day,
            covered=coverage.covered,
            total=coverage.total,
            percent=percent,
            uncategorized=coverage.uncategorized,
        )
    )


def run_capture(store, open_url=urllib.request.urlopen, sleep=time.sleep, now=None):
    """Captura la página de tendencias y luego el RSS. Devuelve el cuerpo de cada fuente."""
    moment = (now or (lambda: datetime.now(BOGOTA)))().astimezone(BOGOTA)
    day = moment.date().isoformat()
    captured_at = moment.isoformat()
    internal = _capture_source(
        store, SOURCE_INTERNAL, google_trends.build_internal_request(),
        day, captured_at, open_url, sleep,
    )  # fmt: skip
    rss = _capture_source(
        store, SOURCE_RSS, google_trends.build_rss_request(),
        day, captured_at, open_url, sleep,
    )  # fmt: skip
    if internal is not None:
        _log_coverage(internal, day)
    queries, requests = store.day_totals(day)
    logger.info(textos.DAY_SUMMARY.format(day=day, queries=queries, requests=requests))
    return {SOURCE_INTERNAL: internal, SOURCE_RSS: rss}


def export_fixtures(store):
    """Copia la última captura de cada fuente a tests/fixtures/."""
    for source in (SOURCE_INTERNAL, SOURCE_RSS):
        try:
            path = store.export_fixture(source, FIXTURES_DIR)
        except LookupError:
            print(textos.NOTHING_TO_EXPORT.format(source=_name(source)))
        else:
            print(textos.EXPORTED.format(path=path))


def main():
    parser = argparse.ArgumentParser(description=textos.COMMAND_DESCRIPTION)
    parser.add_argument("--exportar", action="store_true", help=textos.EXPORT_HELP)
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    store = CaptureStore(DB_PATH)
    try:
        if arguments.exportar:
            export_fixtures(store)
        else:
            run_capture(store)
    finally:
        store.close()


if __name__ == "__main__":
    main()
