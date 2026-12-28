"""Lectura de Google Trends: arma las peticiones y las descarga.

La dirección de la página se confirmó el 2026-12-02 (H2 de la especificación 001):
las tendencias vienen dentro de la página, en el bloque `ds:0`.
"""

import http.client
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from tendencias_bot.domain.trend import Headline, Trend

_PAGE_URL = "https://trends.google.com/trending?geo={country}&hl=es-419&hours=24"
_RSS_URL = "https://trends.google.com/trending/rss?geo={country}"

TIMEOUT_SECONDS = 15
RETRY_WAITS = (2, 4)
TOO_MANY_REQUESTS = 429
SERVER_ERROR_START = 500

DATA_BLOCK = re.compile(
    r"AF_initDataCallback\(\{key: 'ds:0', hash: '\d+', data:(.*?), sideChannel: \{\}\}\);", re.S
)
TERM_POSITION = 0
VOLUME_POSITION = 6
CATEGORIES_POSITION = 10
RSS_NAMESPACE = {"ht": "https://trends.google.com/trending/rss"}


class RateLimited(Exception):
    """Google respondió 429: no se reintenta ese día."""

    def __init__(self, message, attempts):
        super().__init__(message)
        self.attempts = attempts


class DownloadFailed(Exception):
    """La descarga falló y no se va a reintentar más."""

    def __init__(self, message, attempts):
        super().__init__(message)
        self.attempts = attempts


class StructureChanged(Exception):
    """La página de Google ya no tiene la forma que esperamos."""


def build_internal_request(country):
    return urllib.request.Request(_PAGE_URL.format(country=country), method="GET")


def build_rss_request(country):
    return urllib.request.Request(_RSS_URL.format(country=country), method="GET")


def download(request, open_url=urllib.request.urlopen, sleep=time.sleep):
    """Descarga la petición. Devuelve (cuerpo, número de peticiones HTTP).

    Si hay error de red o tiempo agotado reintenta hasta 2 veces, esperando 2 s y luego 4 s.
    """
    return _attempt(request, open_url, sleep, RETRY_WAITS, 1)


def _attempt(request, open_url, sleep, waits_left, attempt_number):
    try:
        with open_url(request, timeout=TIMEOUT_SECONDS) as response:
            return response.read(), attempt_number
    except urllib.error.HTTPError as error:
        if error.code == TOO_MANY_REQUESTS:
            raise RateLimited(
                f"Google respondió 429 en {request.full_url}", attempt_number
            ) from error
        if error.code < SERVER_ERROR_START:
            raise DownloadFailed(f"Google respondió {error.code}", attempt_number) from error
        failure = error
    except (OSError, http.client.HTTPException) as error:
        failure = error
    if not waits_left:
        message = f"Falló la descarga tras {attempt_number} intentos"
        raise DownloadFailed(message, attempt_number) from failure
    sleep(waits_left[0])
    return _attempt(request, open_url, sleep, waits_left[1:], attempt_number + 1)


def parse_trending_page(html):
    """Lee la página de tendencias y devuelve la lista de `Trend`."""
    if isinstance(html, bytes):
        html = html.decode("utf-8")
    match = DATA_BLOCK.search(html)
    if match is None:
        raise StructureChanged("No se encontró el bloque de datos `ds:0` en la página de Google")
    try:
        rows = json.loads(match.group(1))[1]
    except (ValueError, TypeError, IndexError, KeyError) as error:
        raise StructureChanged("No se encontró la lista de filas en `ds:0`") from error
    if not isinstance(rows, list):
        raise StructureChanged("Las filas de `ds:0` (posición 1) no son una lista")
    return [_parse_row(row, number) for number, row in enumerate(rows)]


def _parse_row(row, number):
    if not isinstance(row, list):
        raise StructureChanged(f"La fila {number} no es una lista")
    term = row[TERM_POSITION] if row else None
    if not isinstance(term, str) or not term:
        raise StructureChanged(f"La fila {number} no trae el término en la posición 0")
    volume = row[VOLUME_POSITION] if len(row) > VOLUME_POSITION else None
    if not isinstance(volume, int) or isinstance(volume, bool):
        volume = None
    return Trend(term, volume, _parse_categories(row, number))


def _parse_categories(row, number):
    raw = row[CATEGORIES_POSITION] if len(row) > CATEGORIES_POSITION else None
    if raw is None or raw == []:
        return None
    if not isinstance(raw, list) or not all(_is_int(item) for item in raw):
        raise StructureChanged(
            f"La fila {number} no trae las categorías (lista de números) en la posición 10"
        )
    return tuple(raw)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def parse_trends_rss(xml):
    """Lee el RSS de tendencias. No trae categoría: `category_ids` queda en None."""
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as error:
        raise StructureChanged("El RSS de Google Trends no es un XML válido") from error
    channel = root.find("channel")
    if channel is None:
        raise StructureChanged("El RSS de Google Trends no trae el elemento `channel`")
    return [_parse_rss_item(item, number) for number, item in enumerate(channel.findall("item"))]


def _parse_rss_item(item, number):
    term = (item.findtext("title") or "").strip()
    if not term:
        raise StructureChanged(f"El elemento {number} del RSS no trae el título")
    volume = _parse_traffic(item.findtext("ht:approx_traffic", namespaces=RSS_NAMESPACE))
    headlines = tuple(
        _parse_news_item(news, term) for news in item.findall("ht:news_item", RSS_NAMESPACE)
    )
    return Trend(term, volume, None, headlines)


def _parse_traffic(text):
    try:
        return int((text or "").replace("+", "").replace(",", "").strip())
    except ValueError:
        return None


def _parse_news_item(news, term):
    title = _required_news_field(news, "news_item_title", term)
    url = _required_news_field(news, "news_item_url", term)
    source = (news.findtext("ht:news_item_source", namespaces=RSS_NAMESPACE) or "").strip()
    return Headline(title, source or None, url)


def _required_news_field(news, tag, term):
    value = (news.findtext(f"ht:{tag}", namespaces=RSS_NAMESPACE) or "").strip()
    if not value:
        raise StructureChanged(f"Un titular de «{term}» en el RSS no trae `{tag}`")
    return value
