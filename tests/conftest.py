import pytest

from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.config import load_business


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")


@pytest.fixture
def business(tmp_path):
    env_file = tmp_path / "business.env"
    env_file.write_text("RUBRO=panadería en Bogotá\n", encoding="utf-8")
    return load_business(env_file)


@pytest.fixture
def empty_business(tmp_path):
    env_file = tmp_path / "empty-business.env"
    env_file.write_text("TELEGRAM_BOT_TOKEN=abc\n", encoding="utf-8")
    return load_business(env_file)
