import pytest

from tendencias_bot import textos
from tendencias_bot.config import (
    ENV_PATH,
    SUPPORTED_COUNTRIES,
    MissingToken,
    UnsupportedCountry,
    load_country,
    load_token,
)

TOKEN = "123456:FAKE-token-for-tests"


def write_env(tmp_path, content):
    path = tmp_path / ".env"
    path.write_text(content, encoding="utf-8")
    return path


def test_reads_the_token_ignoring_comments_and_blank_lines(tmp_path):
    path = write_env(tmp_path, f"# nota\n\nOTHER=1\nTELEGRAM_BOT_TOKEN={TOKEN}\n")
    assert load_token(path) == TOKEN


@pytest.mark.parametrize("quote", ['"', "'"])
def test_strips_spaces_and_surrounding_quotes(tmp_path, quote):
    path = write_env(tmp_path, f"TELEGRAM_BOT_TOKEN = {quote}{TOKEN}{quote}  \n")
    assert load_token(path) == TOKEN


def test_ignores_the_secret_token_key(tmp_path):
    path = write_env(tmp_path, "TELEGRAM_SECRET_TOKEN=abc\n")
    with pytest.raises(MissingToken):
        load_token(path)


def test_missing_file_raises_a_clear_message(tmp_path):
    with pytest.raises(MissingToken) as caught:
        load_token(tmp_path / ".env")
    assert ".env.example" in str(caught.value)
    assert "BotFather" in str(caught.value)


def test_empty_value_raises_without_leaking_values(tmp_path):
    path = write_env(tmp_path, "TELEGRAM_BOT_TOKEN=\nOTHER=secreto\n")
    with pytest.raises(MissingToken) as caught:
        load_token(path)
    assert "secreto" not in str(caught.value)


def test_env_path_points_to_the_repository_root():
    assert ENV_PATH.name == ".env"
    assert (ENV_PATH.parent / "pyproject.toml").exists()


def test_reads_a_file_saved_with_a_utf8_bom(tmp_path):
    path = tmp_path / ".env"
    path.write_bytes(b"\xef\xbb\xbf" + f"TELEGRAM_BOT_TOKEN={TOKEN}\n".encode())
    assert load_token(path) == TOKEN


def test_accepts_the_export_prefix(tmp_path):
    path = write_env(tmp_path, f"export TELEGRAM_BOT_TOKEN={TOKEN}\n")
    assert load_token(path) == TOKEN


def test_a_file_that_is_not_utf8_raises_missing_token_without_context(tmp_path):
    path = tmp_path / ".env"
    path.write_bytes(b"TELEGRAM_BOT_TOKEN=\xff\xfe\n")
    with pytest.raises(MissingToken) as caught:
        load_token(path)
    assert "UTF-8" in str(caught.value)
    assert "\\xff" not in str(caught.value)
    assert caught.value.__context__ is None
    assert caught.value.__cause__ is None


def test_without_the_country_line_the_country_is_colombia(tmp_path):
    assert load_country(write_env(tmp_path, f"TELEGRAM_BOT_TOKEN={TOKEN}\n")) == "CO"


def test_without_an_env_file_the_country_is_colombia(tmp_path):
    assert load_country(tmp_path / "missing.env") == "CO"


@pytest.mark.parametrize("line", ["PAIS=", "PAIS=   ", 'PAIS=""', "PAIS = ''"])
def test_an_empty_country_is_colombia_without_an_error(tmp_path, line):
    assert load_country(write_env(tmp_path, f"{line}\n")) == "CO"


@pytest.mark.parametrize("value", ["PE", "pe", " PE ", '"PE"', "'pe'"])
def test_the_country_is_cleaned_and_upper_cased(tmp_path, value):
    assert load_country(write_env(tmp_path, f"PAIS={value}\n")) == "PE"


@pytest.mark.parametrize("value", ["XX", "COL", "Peru", "12"])
def test_an_unsupported_country_raises_a_message_listing_the_valid_ones(tmp_path, value):
    with pytest.raises(UnsupportedCountry) as caught:
        load_country(write_env(tmp_path, f"PAIS={value}\n"))

    message = str(caught.value)
    for code, name in textos.COUNTRY_NAMES.items():
        assert f"{code} {name}" in message
    assert "PAIS=PE" in message


def test_the_supported_countries_are_the_six_of_the_spec():
    assert SUPPORTED_COUNTRIES == ("CO", "PE", "CL", "VE", "AR", "MX")
    assert textos.COUNTRY_NAMES["PE"] == "Perú"
