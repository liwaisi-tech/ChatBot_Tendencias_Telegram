"""Lectura de Google Trends: arma las peticiones y las descarga.

La dirección de la página se confirmó el 2026-12-02 (H2 de la especificación 001):
las tendencias vienen dentro de la página, en el bloque `ds:0`.
"""

import http.client
import time
import urllib.error
import urllib.request

INTERNAL_URL = "https://trends.google.com/trending?geo=CO&hl=es-419&hours=24"
RSS_URL = "https://trends.google.com/trending/rss?geo=CO"

TIMEOUT_SECONDS = 15
RETRY_WAITS = (2, 4)
TOO_MANY_REQUESTS = 429
SERVER_ERROR_START = 500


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


def build_internal_request():
    return urllib.request.Request(INTERNAL_URL, method="GET")


def build_rss_request():
    return urllib.request.Request(RSS_URL, method="GET")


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
