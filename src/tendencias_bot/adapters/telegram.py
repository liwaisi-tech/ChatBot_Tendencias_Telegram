"""Adaptador de Telegram: arma los pedidos y los envía sin dejar el token en errores."""

import http.client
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
    date: int | None = None


def build_get_me_request(token):
    return urllib.request.Request(API_URL.format(token=token, method="getMe"), method="GET")


def build_get_updates_request(token, offset):
    query = urllib.parse.urlencode({"offset": offset, "limit": 1, "timeout": LONG_POLL_SECONDS})
    url = API_URL.format(token=token, method="getUpdates") + "?" + query
    return urllib.request.Request(url, method="GET")


def today_keyboard():
    return {"keyboard": [[{"text": textos.TODAY_BUTTON}]], "resize_keyboard": True}


def categories_keyboard():
    """Las 4 categorías (orden de textos.CATEGORY_NAMES), "Ideas", "Ver otras" y "Cancelar"."""
    labels = [f"{emoji} {name}" for emoji, name in textos.CATEGORY_NAMES.values()]
    labels += [textos.IDEAS_BUTTON, textos.SEE_OTHERS_BUTTON, textos.CANCEL_BUTTON]
    rows = [[{"text": label} for label in labels[i : i + 2]] for i in range(0, len(labels), 2)]
    return {"keyboard": rows, "resize_keyboard": True}


def remove_keyboard():
    return {"remove_keyboard": True}


def build_send_message_request(token, chat_id, text, keyboard=None, html=False):
    body = {"chat_id": chat_id, "text": text}
    if keyboard is not None:
        body["reply_markup"] = keyboard
    if html:
        body["parse_mode"] = "HTML"
        body["link_preview_options"] = {"is_disabled": True}
    return urllib.request.Request(
        API_URL.format(token=token, method="sendMessage"),
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )


def call(request, open_url=urllib.request.urlopen, sleep=time.sleep):
    for wait in (*WAITS, None):
        body, code = _read(request, open_url)
        if body is not None:
            return _parse_answer(body)
        _raise_for_status(code)
        if wait is None:
            raise TelegramError(textos.TELEGRAM_ERROR)
        sleep(wait)


def _read(request, open_url):
    """Devuelve (cuerpo, None) o (None, código HTTP; 0 si fue un fallo de red)."""
    try:
        with open_url(request, timeout=TIMEOUT_SECONDS) as response:
            return response.read(), None
    except urllib.error.HTTPError as error:
        return None, error.code
    except (urllib.error.URLError, http.client.HTTPException, OSError):
        return None, 0


def _raise_for_status(code):
    if code in REJECTED_CODES:
        raise TokenRejected(textos.TOKEN_REJECTED)
    if 0 < code < 500:
        raise TelegramError(textos.TELEGRAM_ERROR)


def _parse_answer(body):
    try:
        data = json.loads(body)
    except ValueError:
        data = None
    if not isinstance(data, dict) or data.get("ok") is not True:
        raise TelegramError(textos.TELEGRAM_ERROR)
    return data


def parse_update(update):
    message = update.get("message") or {}
    text = message.get("text")
    chat_id = (message.get("chat") or {}).get("id")
    date = message.get("date")
    date = date if isinstance(date, int) else None
    if not isinstance(text, str) or chat_id is None:
        return Update(update["update_id"], date=date)
    return Update(update["update_id"], chat_id, text, date)
