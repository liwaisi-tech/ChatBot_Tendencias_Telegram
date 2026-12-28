"""Tendencias del día: una consulta por fuente y por día, compartida por todas las personas."""

import logging
import time
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

from tendencias_bot import textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import SOURCE_INTERNAL, SOURCE_RSS
from tendencias_bot.domain.headlines import attach_headlines
from tendencias_bot.domain.trend import Trend

BOGOTA = ZoneInfo("America/Bogota")

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DayTrends:
    trends: tuple[Trend, ...]
    data_date: date


def _name(source):
    return textos.SOURCE_NAMES[source]


def _saved_body(store, source, country):
    """Devuelve la última respuesta guardada (o None) e informa su fecha."""
    saved = store.latest(source, country)
    if saved is None:
        logger.warning(textos.NOTHING_SAVED.format(source=_name(source)))
        return None
    body, captured_at = saved
    readable = datetime.fromisoformat(captured_at).astimezone(BOGOTA).strftime("%Y-%m-%d %H:%M")
    logger.info(textos.USING_SAVED.format(source=_name(source), date=readable))
    return body


def _request(source, country):
    if source == SOURCE_INTERNAL:
        return google_trends.build_internal_request(country)
    return google_trends.build_rss_request(country)


def _capture_source(store, source, country, day, captured_at, open_url, sleep):
    if store.queried_today(source, day, country):
        logger.info(textos.ALREADY_QUERIED.format(source=_name(source)))
        return _saved_body(store, source, country)
    try:
        body, requests = google_trends.download(
            _request(source, country), open_url=open_url, sleep=sleep
        )
    except google_trends.RateLimited as error:
        return _failed(
            store, source, country, day, ("rate_limited", error.attempts), textos.RATE_LIMITED
        )
    except Exception as error:  # un fallo inesperado no debe tumbar la captura
        requests = getattr(error, "attempts", 1)
        return _failed(store, source, country, day, ("failed", requests), textos.DOWNLOAD_FAILED)
    store.record_capture(source, day, captured_at, body, requests, country)
    logger.info(textos.DOWNLOADED.format(source=_name(source), requests=requests))
    return body


def _failed(store, source, country, day, result, message):
    outcome, requests = result
    store.log_query(day, source, requests, outcome, country)
    logger.warning(message.format(source=_name(source), requests=requests))
    return _saved_body(store, source, country)


def fetch_sources(store, country, open_url, sleep, now):
    """Consulta página y RSS (una vez por día) y devuelve (día, cuerpo de cada fuente)."""
    moment = (now or (lambda: datetime.now(BOGOTA)))().astimezone(BOGOTA)
    day = moment.date().isoformat()
    captured_at = moment.isoformat()
    internal = _capture_source(store, SOURCE_INTERNAL, country, day, captured_at, open_url, sleep)
    rss = _capture_source(store, SOURCE_RSS, country, day, captured_at, open_url, sleep)
    return day, {SOURCE_INTERNAL: internal, SOURCE_RSS: rss}


def _bogota_date(captured_at):
    return datetime.fromisoformat(captured_at).astimezone(BOGOTA).date()


def _last_valid_page(store, country):
    """La captura de la página más reciente que se puede leer, o None."""
    failed = False
    for body, captured_at in store.captures(SOURCE_INTERNAL, country):
        try:
            trends = google_trends.parse_trending_page(body)
        except google_trends.StructureChanged as error:
            logger.warning(textos.STRUCTURE_CHANGED_NO_DATA.format(error=error))
            failed = True
            continue
        data_date = _bogota_date(captured_at)
        if failed:
            logger.warning(textos.STRUCTURE_FALLBACK.format(date=data_date.isoformat()))
        return DayTrends(tuple(trends), data_date)
    return None


def _rss_trends_of_day(store, country, data_date):
    """Tendencias del RSS más reciente legible de ese día, o una lista vacía."""
    for body, captured_at in store.captures(SOURCE_RSS, country):
        if _bogota_date(captured_at) != data_date:
            continue
        try:
            return google_trends.parse_trends_rss(body)
        except google_trends.StructureChanged:
            continue
    logger.warning(textos.HEADLINES_UNAVAILABLE)
    return []


def get_day_trends(store, country, open_url=urllib.request.urlopen, sleep=time.sleep, now=None):
    """Tendencias de la página (con titulares) y fecha de su captura, o None si no hay datos."""
    fetch_sources(store, country, open_url, sleep, now)
    result = _last_valid_page(store, country)
    if result is None:
        return None
    trends = attach_headlines(
        list(result.trends), _rss_trends_of_day(store, country, result.data_date)
    )
    uncategorized = sum(1 for trend in trends if trend.category_ids is None)
    logger.info(textos.UNCATEGORIZED.format(count=uncategorized))
    return DayTrends(tuple(trends), result.data_date)
