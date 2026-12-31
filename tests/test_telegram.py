import http.client
import json
import urllib.error
from pathlib import Path

import pytest

from tendencias_bot import messages, textos
from tendencias_bot.adapters.telegram import (
    TelegramError,
    TokenRejected,
    build_get_updates_request,
    build_send_message_request,
    call,
    categories_keyboard,
    parse_update,
    remove_keyboard,
    today_keyboard,
)
from tendencias_bot.ideas_temas import has_ideas_word

TOKEN = "123456:FAKE-token-for-tests"
FIXTURES = Path(__file__).parent / "fixtures"


def fixture_bytes(name):
    return (FIXTURES / name).read_bytes()


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


class FakeNetwork:
    def __init__(self, script):
        self.script = list(script)
        self.requests = []
        self.timeouts = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        self.timeouts.append(timeout)
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return FakeResponse(step)


class FakeSleep:
    def __init__(self):
        self.calls = []

    def __call__(self, seconds):
        self.calls.append(seconds)


def http_error(code):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    return urllib.error.HTTPError(url, code, "x", http.client.HTTPMessage(), None)


def run(script):
    network, sleep = FakeNetwork(script), FakeSleep()
    request = build_get_updates_request(TOKEN, 5)
    return network, sleep, lambda: call(request, open_url=network, sleep=sleep)


def test_get_updates_request_asks_for_one_update_with_long_poll():
    request = build_get_updates_request(TOKEN, 42)
    assert request.get_method() == "GET"
    assert request.full_url == (
        f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset=42&limit=1&timeout=30"
    )


def test_send_message_request_is_plain_json_without_keyboard():
    request = build_send_message_request(TOKEN, 555, "Hola 👋")
    body = json.loads(request.data)
    assert request.get_method() == "POST"
    assert request.full_url == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert request.get_header("Content-type") == "application/json"
    assert body == {"chat_id": 555, "text": "Hola 👋"}


def test_send_message_request_adds_the_today_button_keyboard():
    request = build_send_message_request(TOKEN, 555, "Hola", keyboard=today_keyboard())
    body = json.loads(request.data)
    assert body["reply_markup"] == {
        "keyboard": [[{"text": textos.TODAY_BUTTON}]],
        "resize_keyboard": True,
    }
    assert "parse_mode" not in body
    assert "link_preview_options" not in body


def test_the_categories_keyboard_has_seven_buttons_in_rows_of_two():
    keyboard = categories_keyboard()
    labels = [[button["text"] for button in row] for row in keyboard["keyboard"]]
    assert labels == [
        ["📰 Noticias y política", "⚽ Deportes"],
        ["🎬 Entretenimiento", "🔬 Ciencia y tecnología"],
        [textos.IDEAS_BUTTON, textos.SEE_OTHERS_BUTTON],
        [textos.CANCEL_BUTTON],
    ]
    assert keyboard["resize_keyboard"] is True


def test_every_category_button_label_is_recognized_by_the_messages():
    labels = [b["text"] for row in categories_keyboard()["keyboard"] for b in row]
    categories = [messages.category_for(label) for label in labels[:4]]
    assert all(category is not None for category in categories)
    assert len(set(categories)) == 4
    assert has_ideas_word(labels[4])
    assert messages.is_see_others(labels[5])
    assert messages.is_cancel(labels[6])


def test_remove_keyboard_is_sent_as_reply_markup():
    request = build_send_message_request(TOKEN, 555, "Listo", keyboard=remove_keyboard())
    assert json.loads(request.data)["reply_markup"] == {"remove_keyboard": True}


def test_html_messages_carry_the_parse_mode_and_no_link_preview():
    request = build_send_message_request(TOKEN, 555, "<b>x</b>", html=True)
    body = json.loads(request.data)
    assert body["parse_mode"] == "HTML"
    assert body["link_preview_options"] == {"is_disabled": True}
    assert "reply_markup" not in body


def test_call_returns_the_parsed_response_with_a_40_second_timeout():
    network, _, attempt = run([fixture_bytes("telegram_get_updates_2026-12-27.json")])
    data = attempt()
    assert data["result"][0]["update_id"] == 100000001
    assert network.timeouts == [40]


def test_call_retries_network_errors_twice_with_growing_waits_then_fails():
    network, sleep, attempt = run([urllib.error.URLError("x")] * 3)
    with pytest.raises(TelegramError):
        attempt()
    assert len(network.requests) == 3
    assert sleep.calls == [2, 4]


def test_call_retries_http_protocol_errors_as_network_errors():
    body = fixture_bytes("telegram_send_message_2026-12-27.json")
    network, sleep, attempt = run([http.client.RemoteDisconnected("x"), body])
    assert attempt()["ok"] is True
    assert sleep.calls == [2]


def test_call_retries_a_server_error_and_then_succeeds():
    body = fixture_bytes("telegram_send_message_2026-12-27.json")
    network, sleep, attempt = run([http_error(502), body])
    assert attempt()["ok"] is True
    assert len(network.requests) == 2
    assert sleep.calls == [2]


@pytest.mark.parametrize("code", [401, 404])
def test_call_raises_token_rejected_without_retry(code):
    network, sleep, attempt = run([http_error(code)])
    with pytest.raises(TokenRejected):
        attempt()
    assert len(network.requests) == 1
    assert sleep.calls == []


def test_call_does_not_retry_other_client_errors():
    network, sleep, attempt = run([http_error(400)])
    with pytest.raises(TelegramError):
        attempt()
    assert len(network.requests) == 1
    assert sleep.calls == []


def test_call_rejects_an_answer_with_ok_false():
    network, _, attempt = run([fixture_bytes("telegram_unauthorized_2026-12-27.json")])
    with pytest.raises(TelegramError):
        attempt()
    assert len(network.requests) == 1


def test_call_rejects_a_body_that_is_not_json():
    _, _, attempt = run([b"<html>"])
    with pytest.raises(TelegramError):
        attempt()


def test_parse_update_reads_a_text_message():
    data = json.loads(fixture_bytes("telegram_get_updates_2026-12-27.json"))
    update = parse_update(data["result"][0])
    assert (update.update_id, update.chat_id, update.text) == (
        100000001,
        555000111,
        "Tendencias de hoy",
    )


def test_parse_update_keeps_the_id_of_non_text_updates():
    update = parse_update({"update_id": 7, "edited_message": {"text": "x"}})
    assert (update.update_id, update.chat_id, update.text) == (7, None, None)


def test_parse_update_ignores_messages_without_text():
    raw = {"update_id": 8, "message": {"chat": {"id": 1}, "photo": []}}
    assert parse_update(raw).text is None


def test_parse_update_reads_the_date_of_the_message():
    data = json.loads(fixture_bytes("telegram_get_updates_2026-12-27.json"))
    assert parse_update(data["result"][0]).date == 1796644800


def test_parse_update_has_no_date_when_the_message_does_not_bring_one():
    raw = {"update_id": 9, "message": {"chat": {"id": 1}, "text": "hola"}}
    assert parse_update(raw).date is None


@pytest.mark.parametrize(
    "failure",
    [
        http_error(500),
        http_error(401),
        http_error(404),
        http_error(400),
        urllib.error.URLError(f"fallo en {TOKEN}"),
        TimeoutError(TOKEN),
        http.client.RemoteDisconnected(TOKEN),
        http.client.IncompleteRead(b"x"),
        fixture_bytes("telegram_unauthorized_2026-12-27.json"),
        b"<html>",
    ],
)
def test_the_token_never_appears_in_any_raised_error(failure):
    _, _, attempt = run([failure] * 3)
    with pytest.raises(TelegramError) as caught:
        attempt()
    error = caught.value
    assert error.__cause__ is None
    assert error.__context__ is None
    for text in (str(error), repr(error)):
        assert TOKEN not in text
        assert "api.telegram.org" not in text
