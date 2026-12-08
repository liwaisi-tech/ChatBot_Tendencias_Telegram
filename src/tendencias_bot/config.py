"""Lectura del token de Telegram desde el archivo .env."""

from pathlib import Path

from tendencias_bot import textos

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
TOKEN_KEY = "TELEGRAM_BOT_TOKEN"


class MissingToken(Exception):
    """Falta el token de Telegram o está vacío."""


def load_token(path=ENV_PATH):
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        raise MissingToken(textos.MISSING_TOKEN) from None
    for line in lines:
        key, _, value = line.partition("=")
        if key.strip() == TOKEN_KEY and _clean(value):
            return _clean(value)
    raise MissingToken(textos.MISSING_TOKEN)


def _clean(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1].strip()
    return value
