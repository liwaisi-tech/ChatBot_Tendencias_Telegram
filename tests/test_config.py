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
