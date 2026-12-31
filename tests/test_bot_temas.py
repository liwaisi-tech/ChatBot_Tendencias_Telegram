"""Pruebas del mensaje «temas» (C13 de la especificación 007-mejora)."""

import pytest
from bot_fakes import GET_ME, SEND_OK, FakeInternet, start, updates_body
from test_bot_ideas import ask, day_with

from tendencias_bot import bot
from tendencias_bot.adapters import telegram
from tendencias_bot.temas import TOPICS, Topic

EXPECTED = "\n".join(
    [
        "🧩 Temas que puedes pedir en «ideas»:",
        "Ciencia y tecnología",
        "Entretenimiento",
        "Deportes",
        "Comida y bebida",
        "Belleza y moda",
        "Compras",
        "Salud",
        "Viajes y transporte",
        "Mascotas y animales",
        "Negocios y finanzas",
        "Juegos",
        "Autos y vehículos",
        "Empleo y educación",
        "Clima",
        "Pasatiempos",
        "",
        "Ejemplo: ideas comida, entretenimiento",
    ]
)


@pytest.mark.parametrize(
    "text", ["temas", "Temas", "TEMAS", "  temas  ", "temas?", "¿temas?", "Temas!"]
)
def test_c13_the_word_gives_the_exact_list(store, business, text):
    reply = ask(text, store, business)

    assert reply.text == EXPECTED
    assert reply.keyboard == telegram.remove_keyboard()
    assert reply.html is False


def test_c13_with_an_empty_business_it_also_answers_the_list(store, empty_business):
    internet = FakeInternet({})

    reply = ask("temas", store, empty_business, internet=internet)

    assert reply.text == EXPECTED
    assert internet.google_requests == []


def test_c13_on_a_new_day_it_does_not_trigger_the_download(store, business):
    internet = FakeInternet(
        {"getMe": [GET_ME], "getUpdates": [updates_body(1, "temas")], "sendMessage": [SEND_OK]}
    )

    start(internet, store, business, 1)

    assert internet.google_requests == []
    assert internet.sent_texts() == [EXPECTED]


def test_c13_a_trend_named_temas_does_not_win(store, business, monkeypatch):
    monkeypatch.setattr(bot, "get_day_trends", lambda *args: day_with("temas"))

    assert ask("temas", store, business).text == EXPECTED


def test_c13_ideas_temas_gives_the_plain_ideas(store, business):
    assert ask("ideas temas", store, business).text == ask("ideas", store, business).text


def test_c13_a_new_row_in_the_table_shows_up_in_the_list(store, business, monkeypatch):
    monkeypatch.setattr(bot, "TOPICS", (*TOPICS, Topic("Arte", ("arte",), (99,))))

    lines = ask("temas", store, business).text.splitlines()

    assert lines[-4:] == [
        "Pasatiempos",
        "Arte",
        "",
        "Ejemplo: ideas comida, entretenimiento",
    ]


def test_c13_temas_with_signs_makes_no_google_request(store, business):
    internet = FakeInternet({})

    assert ask("¿temas?", store, business, internet=internet).text == EXPECTED
    assert internet.google_requests == []
