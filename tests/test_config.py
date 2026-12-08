import pytest

from tendencias_bot.config import ENV_PATH, MissingToken, load_token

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
