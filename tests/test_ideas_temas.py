"""Pruebas de la detección de «ideas» y la lectura de temas (C1, C2, C8 y C9 de la 007-mejora)."""

import pytest

from tendencias_bot.ideas_temas import has_ideas_word, is_topics_request, read_topics
from tendencias_bot.temas import TOPICS, Topic


def names(text, table=TOPICS):
    return [topic.name for topic in read_topics(text, table).topics]


@pytest.mark.parametrize(
    "text",
    [
        "ideas",
        "Idea",
        "dame ideas para mi negocio usando el tema comidas",
        "¿ideas?",
        "ideas:",
        "💡 Ideas para mi negocio",
        "comida, ideas",
    ],
)
def test_c1_the_whole_word_ideas_or_idea_activates_the_command(text):
    assert has_ideas_word(text)


@pytest.mark.parametrize("text", ["ideal", "ideasx", "idealista", "deportes", "", "💡"])
def test_c1_a_longer_word_does_not_activate_the_command(text):
    assert not has_ideas_word(text)


def test_c2_the_spec_examples_give_the_topics_in_the_order_written():
    assert names("ideas para mi negocio incluye las tendencias de Tecnología, entretenimiento") == [
        "Ciencia y tecnología",
        "Entretenimiento",
    ]
    assert names("dame ideas para mi negocio usando el tema comidas") == ["Comida y bebida"]
    assert names("ideas ciencia y tecnología") == ["Ciencia y tecnología"]


def test_c2_every_visible_name_gives_its_own_topic_without_unknown_words():
    for topic in TOPICS:
        request = read_topics(f"ideas {topic.name}", TOPICS)

        assert [item.name for item in request.topics] == [topic.name]
        assert request.unknown == []


def test_c2_negocio_is_filler_but_negocios_is_a_topic():
    assert names("ideas para mi negocio") == []
    assert names("ideas negocios") == ["Negocios y finanzas"]


def test_c2_repeated_topics_keep_the_first_position():
    assert names("ideas deportes, comida, futbol, tecnologia, ciencia") == [
        "Deportes",
        "Comida y bebida",
        "Ciencia y tecnología",
    ]


def test_c8_unknown_words_keep_their_order_without_repeats_and_normalized():
    request = read_topics("ideas comida, Tecnolgía, buenas, tecnolgia", TOPICS)

    assert [topic.name for topic in request.topics] == ["Comida y bebida"]
    assert request.unknown == ["tecnolgia", "buenas"]
    assert request.politics == []


def test_c9_politics_words_are_not_topics_and_not_unknown():
    request = read_topics("ideas politica, gobierno, noticias, buenas, Política", TOPICS)

    assert request.topics == []
    assert request.politics == ["politica", "gobierno", "noticias"]
    assert request.unknown == ["buenas"]


@pytest.mark.parametrize(
    "text", ["¿ideas comida?", "ideas comida.", "¡ideas! comida:;", "ideas ¿comida?"]
)
def test_punctuation_at_the_edges_of_a_word_is_stripped(text):
    assert names(text) == ["Comida y bebida"]


def test_punctuation_stripped_words_are_reported_without_signs():
    assert read_topics("ideas tecnolgia!", TOPICS).unknown == ["tecnolgia"]


def test_a_new_row_in_the_table_is_recognized():
    table = (*TOPICS, Topic("Arte", ("arte",), (99,)))

    assert names("ideas arte", table) == ["Arte"]


@pytest.mark.parametrize(
    "text",
    ["ideas (comida)", "ideas «comida»", "ideas - comida", "ideas 🍕 comida", 'ideas "comida"'],
)
def test_wider_signs_at_the_edges_of_a_word_are_stripped(text):
    request = read_topics(text, TOPICS)

    assert [topic.name for topic in request.topics] == ["Comida y bebida"]
    assert request.unknown == []


@pytest.mark.parametrize("text", ["«ideas»", "(ideas)", "¿ideas?", "'ideas'"])
def test_ideas_is_found_inside_signs(text):
    assert has_ideas_word(text)


@pytest.mark.parametrize("text", ["ideas 🍕", "ideas -", "ideas «»"])
def test_a_piece_with_only_signs_is_not_a_word(text):
    assert read_topics(text, TOPICS).unknown == []


def test_signs_inside_a_word_are_kept():
    assert read_topics("ideas comida/deportes", TOPICS).unknown == ["comida/deportes"]


@pytest.mark.parametrize("text", ["temas?", "¿temas?", "Temas!", " (temas) ", "«temas»"])
def test_c13_temas_with_signs_is_the_topics_request(text):
    assert is_topics_request(text)


@pytest.mark.parametrize("text", ["ideas temas", "temas comida", "temas, ideas", "", "?"])
def test_c13_only_the_single_word_temas_is_the_topics_request(text):
    assert not is_topics_request(text)
