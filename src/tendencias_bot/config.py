"""Lectura del token de Telegram y del país (PAIS) desde el archivo .env.

No se admiten comentarios después del valor: `CLAVE=valor # nota` guarda toda la línea.
"""

from pathlib import Path

from tendencias_bot import textos

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
TOKEN_KEY = "TELEGRAM_BOT_TOKEN"
COUNTRY_KEY = "PAIS"
BUSINESS_KEY = "RUBRO"
BUSINESS_LIMIT = 200
DEFAULT_COUNTRY = "CO"
SUPPORTED_COUNTRIES = tuple(textos.COUNTRY_NAMES)


class MissingToken(Exception):
    """Falta el token de Telegram o está vacío."""


def load_token(path=ENV_PATH):
    text, problem = _read_text(path)
    for line in text.splitlines():
        key, _, value = line.partition("=")
        if key.strip().removeprefix("export").strip() == TOKEN_KEY and _clean(value):
            return _clean(value)
    raise MissingToken(problem)


class UnsupportedCountry(Exception):
    """PAIS no es uno de los países admitidos."""


def load_country(path=ENV_PATH):
    """Código de país de PAIS; Colombia si falta o está vacío."""
    text, _ = _read_text(path)
    for line in text.splitlines():
        key, _, value = line.partition("=")
        if key.strip().removeprefix("export").strip() == COUNTRY_KEY and _clean(value):
            return _validated(_clean(value))
    return DEFAULT_COUNTRY


class BusinessTooLong(Exception):
    """RUBRO tiene más de BUSINESS_LIMIT caracteres."""


def load_business(path=ENV_PATH):
    """Negocio de RUBRO; cadena vacía si falta o está vacío."""
    text, _ = _read_text(path)
    for line in text.splitlines():
        key, _, value = line.partition("=")
        if key.strip().removeprefix("export").strip() == BUSINESS_KEY and _clean(value):
            business = _clean(value)
            if len(business) > BUSINESS_LIMIT:
                raise BusinessTooLong(textos.BUSINESS_TOO_LONG)
            return business
    return ""


def _validated(value):
    country = value.upper()
    if country not in SUPPORTED_COUNTRIES:
        names = ", ".join(f"{code} {name}" for code, name in textos.COUNTRY_NAMES.items())
        raise UnsupportedCountry(textos.UNSUPPORTED_COUNTRY.format(value=value, countries=names))
    return country


def _read_text(path):
    """Devuelve (texto, mensaje de problema si no se encuentra el token)."""
    try:
        return Path(path).read_text(encoding="utf-8-sig"), textos.MISSING_TOKEN
    except UnicodeDecodeError:
        return "", textos.ENV_NOT_UTF8
    except OSError:
        return "", textos.MISSING_TOKEN


def _clean(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1].strip()
    return value
