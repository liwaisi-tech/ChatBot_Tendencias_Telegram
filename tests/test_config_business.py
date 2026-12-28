"""Pruebas de la lectura de RUBRO desde .env (C1 y C1c de la especificación 007)."""

import pytest

from tendencias_bot import textos
from tendencias_bot.config import BUSINESS_LIMIT, BusinessTooLong, load_business

TOKEN = "123456:FAKE-token-for-tests"


def write_env(tmp_path, content):
    path = tmp_path / ".env"
    path.write_text(content, encoding="utf-8")
    return path


def test_reads_the_business(tmp_path):
    path = write_env(tmp_path, f"TELEGRAM_BOT_TOKEN={TOKEN}\nRUBRO=panadería en Bogotá\n")
    assert load_business(path) == "panadería en Bogotá"


@pytest.mark.parametrize(
    "raw", ['"panadería en Bogotá"', "'panadería en Bogotá'", "  panadería en Bogotá  "]
)
def test_cleans_spaces_and_surrounding_quotes_like_the_token(tmp_path, raw):
    assert load_business(write_env(tmp_path, f"RUBRO={raw}\n")) == "panadería en Bogotá"


@pytest.mark.parametrize("content", ["", "OTHER=1\n", "RUBRO=\n", "RUBRO=   \n", 'RUBRO=""\n'])
def test_missing_empty_or_blank_business_is_empty(tmp_path, content):
    assert load_business(write_env(tmp_path, content)) == ""


def test_missing_file_gives_empty_business(tmp_path):
    assert load_business(tmp_path / "no-existe.env") == ""


def test_exactly_the_limit_is_accepted(tmp_path):
    business = "a" * BUSINESS_LIMIT
    assert load_business(write_env(tmp_path, f"RUBRO={business}\n")) == business


def test_over_the_limit_after_cleaning_stops_with_a_clear_message(tmp_path):
    business = "secreto" + "a" * BUSINESS_LIMIT
    path = write_env(tmp_path, f"TELEGRAM_BOT_TOKEN={TOKEN}\nRUBRO={business}\n")

    with pytest.raises(BusinessTooLong) as error:
        load_business(path)

    message = str(error.value)
    assert message == textos.BUSINESS_TOO_LONG
    assert "200" in message
    assert "RUBRO=panadería en Bogotá" in message
    assert business not in message
    assert TOKEN not in message


def test_quotes_do_not_count_toward_the_limit(tmp_path):
    business = "a" * BUSINESS_LIMIT
    assert load_business(write_env(tmp_path, f'RUBRO="{business}"\n')) == business
