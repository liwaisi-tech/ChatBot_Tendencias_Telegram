"""Pruebas de «ideas» por temas en el bot (C1, C3, C8 a C11 de la especificación 007-mejora).

Fixture: respuesta real capturada el 2026-12-02.
"""

import urllib.error

from bot_fakes import (
    GET_ME,
    SEND_OK,
    TODAY,
    FakeInternet,
    start,
    trends_of_the_day,
    updates_body,
)
from test_bot_ideas import DATES_OF_THE_DAY, ask, day_with

from tendencias_bot import bot, messages, textos
from tendencias_bot.adapters import google_trends
from tendencias_bot.domain.ideas import pick_ideas
from tendencias_bot.ideas_temas import read_topics, with_note
from tendencias_bot.palabras_fuera import BLOCKED_WORDS
from tendencias_bot.temas import TOPICS

SPORTS_AND_FOOD = ["Deportes", "Comida y bebida"]


def expected(text, business, names):
    request = read_topics(text, TOPICS)
    ids = [topic.category_ids for topic in request.topics]
    ideas = pick_ideas(trends_of_the_day(), BLOCKED_WORDS, ids or None)
    shown = messages.ideas_message(
        ideas, DATES_OF_THE_DAY, business, TODAY, TODAY, "CO", topic_names=names
    )
    return with_note(shown, request, TOPICS)


def test_c1_a_phrase_with_topics_gives_only_those_topics(store, business):
    reply = ask("Dame ideas para mi negocio usando el tema deportes, comidas", store, business)

    assert reply.text == expected("ideas deportes comida", business, SPORTS_AND_FOOD)
    assert reply.text.splitlines()[2] == "Temas: Deportes, Comida y bebida"
    assert reply.keyboard == {"remove_keyboard": True}
    assert reply.html is False


def test_c1_the_topics_can_come_before_the_word_ideas(store, business):
    reply = ask("deportes, comida ideas", store, business)

    assert reply.text == expected("ideas deportes comida", business, SPORTS_AND_FOOD)


def test_c1_punctuation_around_ideas_activates_the_command(store, business):
    assert ask("¿ideas?", store, business).text == ask("ideas", store, business).text


def test_c1_a_longer_word_does_not_activate_the_command(store, business):
    reply = ask("ideal", store, business)

    assert reply.text.startswith(textos.NOT_FOUND.format(text="ideal"))


def test_c1_a_trend_named_like_the_ideas_phrase_does_not_win(business):
    day = day_with("ideas de regalos")

    reply = bot._day_reply("ideas de regalos", day, TODAY, "CO", business)

    assert reply.text.startswith("No reconocí: regalos.")
    assert "Negocio: panadería en Bogotá" in reply.text
    assert reply.html is False


def test_c3_the_button_text_gives_the_same_message_as_ideas(store, business):
    assert ask(textos.IDEAS_BUTTON, store, business).text == ask("ideas", store, business).text


def test_c8_unknown_words_get_the_note_at_the_end_with_a_topic(store, business):
    reply = ask("ideas deportes, tecnolgia", store, business)

    assert reply.text == expected("ideas deportes, tecnolgia", business, ["Deportes"])
    assert "No reconocí: tecnolgia. Temas que puedes usar:" in reply.text.splitlines()[-1]


def test_c8_unknown_words_get_the_note_first_without_topics(store, business):
    reply = ask("dame ideas buenas para vender", store, business)

    assert reply.text.startswith("No reconocí: buenas, vender. Temas que puedes usar: ")
    assert reply.text.endswith(ask("ideas", store, business).text)


def test_c9_politics_gets_its_note_first_without_topics(store, business):
    reply = ask("ideas politica", store, business)

    assert reply.text.startswith("La política no entra en las ideas para publicar. Temas")
    assert reply.text.endswith(ask("ideas", store, business).text)


def test_c10_an_empty_business_answers_before_reading_topics_and_without_google(
    store, empty_business
):
    internet = FakeInternet({})

    reply = ask("ideas deportes", store, empty_business, internet=internet)

    assert reply.text == messages.no_business_message()
    assert internet.google_requests == []


def test_c10_without_data_the_topics_line_and_the_note_still_come_out(store, business):
    limited = urllib.error.HTTPError(
        google_trends.build_internal_request("CO").full_url, 429, "x", {}, None
    )
    internet = FakeInternet({}, internal=[limited], rss=[limited])

    reply = ask("ideas deportes, buenas", store, business, internet=internet)

    lines = reply.text.split("\n")
    assert lines[:2] == ["Negocio: panadería en Bogotá", "Temas: Deportes"]
    assert lines[-1].startswith("No reconocí: buenas.")


def test_c11_ideas_with_topics_after_a_query_today_make_no_google_request(store, business):
    ask("hola", store, business)
    internet = FakeInternet(
        {
            "getMe": [GET_ME],
            "getUpdates": [updates_body(1, "ideas deportes, comida")],
            "sendMessage": [SEND_OK],
        }
    )

    start(internet, store, business, 1)

    assert internet.google_requests == []
    assert len(internet.sent("sendMessage")) == 1


def test_a_sign_only_piece_gives_the_same_message_as_ideas(store, business):
    assert ask("ideas 🍕", store, business).text == ask("ideas", store, business).text
