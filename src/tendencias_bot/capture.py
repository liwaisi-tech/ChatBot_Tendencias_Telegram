"""Captura cruda del día: descarga cada fuente una vez y la guarda en SQLite."""

import argparse
import logging
import sys
import time
import urllib.request
from pathlib import Path

from tendencias_bot import textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import SOURCE_INTERNAL, SOURCE_RSS, CaptureStore
from tendencias_bot.config import UnsupportedCountry, load_country
from tendencias_bot.day_trends import fetch_sources
from tendencias_bot.domain.categories import measure_coverage

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = REPO_ROOT / "data" / "tendencias.db"
FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"

logger = logging.getLogger(__name__)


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


def run_capture(store, country, open_url=urllib.request.urlopen, sleep=time.sleep, now=None):
    """Captura la página de tendencias y luego el RSS. Devuelve el cuerpo de cada fuente."""
    day, bodies = fetch_sources(store, country, open_url, sleep, now)
    if bodies[SOURCE_INTERNAL] is not None:
        _log_coverage(bodies[SOURCE_INTERNAL], day)
    queries, requests = store.day_totals(day)
    logger.info(textos.DAY_SUMMARY.format(day=day, queries=queries, requests=requests))
    return bodies


def export_fixtures(store, country):
    """Copia la última captura de cada fuente, del país configurado, a tests/fixtures/."""
    for source in (SOURCE_INTERNAL, SOURCE_RSS):
        try:
            path = store.export_fixture(source, FIXTURES_DIR, country)
        except LookupError:
            print(textos.NOTHING_TO_EXPORT.format(source=textos.SOURCE_NAMES[source]))
        else:
            print(textos.EXPORTED.format(path=path))


def main():
    parser = argparse.ArgumentParser(description=textos.COMMAND_DESCRIPTION)
    parser.add_argument("--exportar", action="store_true", help=textos.EXPORT_HELP)
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    try:
        country = load_country()
    except UnsupportedCountry as error:
        print(error, file=sys.stderr)
        sys.exit(1)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    store = CaptureStore(DB_PATH)
    try:
        if arguments.exportar:
            export_fixtures(store, country)
        else:
            run_capture(store, country)
    finally:
        store.close()


if __name__ == "__main__":
    main()
