import pytest

from tendencias_bot.adapters.capture_store import CaptureStore


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")
