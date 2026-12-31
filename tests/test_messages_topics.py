"""Pruebas de los mensajes de «ideas» con temas (C6 a C10 de la especificación 007-mejora)."""

from datetime import date

from tendencias_bot import textos
from tendencias_bot.domain.dates import UpcomingDate
from tendencias_bot.domain.trend import Trend
from tendencias_bot.ideas_temas import read_topics, with_note
from tendencias_bot.messages import (
    TELEGRAM_LIMIT,
    ideas_message,
    ideas_without_data_message,
)
from tendencias_bot.temas import TOPICS

DAY = date(2026, 12, 27)
OLD_DAY = date(2026, 12, 20)
BUSINESS = "panadería en Bogotá"
SOME_DATES = [UpcomingDate(date(2026, 12, 31), "Fin de año", (), 40)]
TREND = Trend("lindsay lohan", 5000, (4,))
LIST_NOTE = "Temas que puedes usar: " + ", ".join(topic.name for topic in TOPICS) + "."


def message(trends, **options):
    return ideas_message(trends, SOME_DATES, BUSINESS, DAY, DAY, "CO", **options)


def test_c7_the_topics_line_goes_right_after_the_business():
    lines = message([TREND], topic_names=["Entretenimiento", "Deportes"]).split("\n")

    assert lines[1:3] == [
        "Negocio: panadería en Bogotá",
        "Temas: Entretenimiento, Deportes",
    ]


def test_c7_without_topics_the_message_is_the_one_of_spec_007():
    assert message([TREND]) == message([TREND], topic_names=[])
    assert "Temas:" not in message([TREND])


def test_c6_with_topics_and_no_trends_the_section_says_so():
    lines = message([], topic_names=["Comida y bebida", "Salud"]).split("\n")

    assert lines[-2:] == [
        textos.TRENDS_TITLE,
        "Hoy no hay tendencias de Comida y bebida, Salud. "
        "Escribe «ideas» para ver las de todos los temas.",
    ]
    assert "🗓️ Fechas que vienen" in lines


def test_c6_without_topics_and_no_trends_keeps_the_spec_007_sentence():
    assert message([]).endswith(textos.NO_IDEAS)


def test_c10_without_data_the_topics_line_follows_the_business():
    lines = ideas_without_data_message(SOME_DATES, BUSINESS, DAY, topic_names=["Salud"]).split("\n")

    assert lines[:2] == ["Negocio: panadería en Bogotá", "Temas: Salud"]
    assert lines[-2:] == [textos.TRENDS_TITLE, textos.NO_DATA]


def test_c8_unknown_words_go_at_the_end_when_some_word_is_a_topic():
    request = read_topics("ideas comida, tecnolgia", TOPICS)
    base = message([TREND], topic_names=["Comida y bebida"])

    assert with_note(base, request, TOPICS) == f"{base}\n\nNo reconocí: tecnolgia. {LIST_NOTE}"


def test_c8_unknown_words_go_first_when_no_word_is_a_topic():
    request = read_topics("dame ideas buenas para vender", TOPICS)
    base = message([TREND])

    assert with_note(base, request, TOPICS) == f"No reconocí: buenas, vender. {LIST_NOTE}\n\n{base}"


def test_c9_politics_goes_first_then_unknown_and_the_list_once():
    request = read_topics("ideas politica, buenas", TOPICS)
    base = message([TREND])

    note = f"La política no entra en las ideas para publicar. No reconocí: buenas. {LIST_NOTE}"
    assert with_note(base, request, TOPICS) == f"{note}\n\n{base}"
    assert with_note(base, request, TOPICS).count("Temas que puedes usar") == 1


def test_c9_only_politics_gets_the_politics_sentence_and_the_list():
    request = read_topics("ideas politica", TOPICS)

    note = with_note("x", request, TOPICS)

    assert note == f"La política no entra en las ideas para publicar. {LIST_NOTE}\n\nx"


def test_c9_politics_with_a_topic_goes_at_the_end():
    request = read_topics("ideas gobierno comida", TOPICS)

    note = with_note("x", request, TOPICS)

    assert note == f"x\n\nLa política no entra en las ideas para publicar. {LIST_NOTE}"


def test_c10_the_notes_also_apply_with_old_data_and_without_data():
    old = ideas_message([TREND], SOME_DATES, BUSINESS, OLD_DAY, DAY, "CO")
    without = ideas_without_data_message(SOME_DATES, BUSINESS, DAY)
    unknown = read_topics("ideas buenas", TOPICS)
    with_topic = read_topics("ideas comida, buenas", TOPICS)

    assert with_note(old, unknown, TOPICS).endswith(old)
    assert with_note(old, with_topic, TOPICS).startswith(old)
    assert with_note(without, unknown, TOPICS).endswith(without)
    assert with_note(without, with_topic, TOPICS).startswith(without)


def test_without_notes_the_message_is_unchanged():
    request = read_topics("ideas comida", TOPICS)

    assert with_note("x", request, TOPICS) == "x"


def test_the_longest_message_with_notes_fits_in_telegram():
    request = read_topics("ideas politica " + " ".join(f"palabra{n}" for n in range(20)), TOPICS)

    assert len(with_note(message([TREND] * 5), request, TOPICS)) <= TELEGRAM_LIMIT
