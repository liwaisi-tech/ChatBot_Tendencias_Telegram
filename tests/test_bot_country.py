import pytest
from bot_fakes import TOKEN, FakeInternet, at_day, no_sleep

from tendencias_bot import bot, textos


@pytest.mark.parametrize("value", ["XX", "COL", "Peru", "12"])
def test_main_with_an_unsupported_country_stops_before_any_request(
    tmp_path, monkeypatch, capsys, value
):
    db_path = tmp_path / "data" / "tendencias.db"
    monkeypatch.setattr(bot, "DB_PATH", db_path)
    env_file = tmp_path / ".env"
    env_file.write_text(f"TELEGRAM_BOT_TOKEN={TOKEN}\nPAIS={value}\n", encoding="utf-8")
    internet = FakeInternet({})

    with pytest.raises(SystemExit) as caught:
        bot.main(env_path=env_file, open_url=internet, sleep=no_sleep)

    assert caught.value.code == 1
    captured = capsys.readouterr()
    for code, name in textos.COUNTRY_NAMES.items():
        assert f"{code} {name}" in captured.err
    assert "PAIS=PE" in captured.err
    assert TOKEN not in captured.err + captured.out
    assert internet.telegram_requests == []
    assert internet.google_requests == []
    assert not db_path.exists()


def test_c5b_start_with_peru_welcomes_with_the_country_name(store, business):
    internet = FakeInternet({})

    reply = bot.reply_for("/start", store, "PE", business, internet, no_sleep, at_day())

    assert "Te cuento de qué habla Perú hoy" in reply.text
    assert "Colombia" not in reply.text
    assert internet.google_requests == []
