"""Adaptador de Telegram: arma los pedidos y los envía sin dejar el token en errores."""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from tendencias_bot import textos

API_URL = "https://api.telegram.org/bot{token}/{method}"
LONG_POLL_SECONDS = 30
TIMEOUT_SECONDS = 40
WAITS = (2, 4)
REJECTED_CODES = (401, 404)


class TelegramError(Exception):
    """Telegram no respondió bien. El mensaje nunca lleva el token ni la URL."""


class TokenRejected(TelegramError):
    """Telegram no aceptó el token."""


@dataclass(frozen=True)
class Update:
    update_id: int
    chat_id: int | None = None
    text: str | None = None


def build_get_updates_request(token, offset):
    query = urllib.parse.urlencode({"offset": offset, "limit": 1, "timeout": LONG_POLL_SECONDS})
    url = API_URL.format(token=token, method="getUpdates") + "?" + query
    return urllib.request.Request(url, method="GET")


def build_send_message_request(token, chat_id, text, keyboard=False):
    body = {"chat_id": chat_id, "text": text}
    if keyboard:
        body["reply_markup"] = {
            "keyboard": [[{"text": textos.TODAY_BUTTON}]],
            "resize_keyboard": True,
        }
    return urllib.request.Request(
        API_URL.format(token=token, method="sendMessage"),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )


def call(request, open_url=urllib.request.urlopen, sleep=time.sleep):
    for wait in (*WAITS, None):
        try:
            return _parse_answer(_read(request, open_url))
        except _Retryable:
            if wait is None:
                raise TelegramError(textos.TELEGRAM_ERROR) from None
            sleep(wait)


class _Retryable(Exception):
    pass


def _read(request, open_url):
    try:
        with open_url(request, timeout=TIMEOUT_SECONDS) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        _raise_for_status(error.code)
    except (urllib.error.URLError, OSError):
        pass
    raise _Retryable from None


def _raise_for_status(code):
    if code in REJECTED_CODES:
        raise TokenRejected(textos.TOKEN_REJECTED) from None
    if code < 500:
        raise TelegramError(textos.TELEGRAM_ERROR) from None


def _parse_answer(body):
    try:
        data = json.loads(body)
    except ValueError:
        raise TelegramError(textos.TELEGRAM_ERROR) from None
    if not isinstance(data, dict) or data.get("ok") is not True:
        raise TelegramError(textos.TELEGRAM_ERROR)
    return data


def parse_update(update):
    message = update.get("message") or {}
    text = message.get("text")
    chat_id = (message.get("chat") or {}).get("id")
    if not isinstance(text, str) or chat_id is None:
        return Update(update["update_id"])
    return Update(update["update_id"], chat_id, text)
