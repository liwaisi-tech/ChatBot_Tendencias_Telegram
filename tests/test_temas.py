"""Pruebas de la tabla de temas de «ideas» (spec 007-mejora, tabla de temas y C2)."""

from tendencias_bot.domain.ideas import plain_text
from tendencias_bot.temas import FILLER_WORDS, POLITICS_WORDS, TOPICS

SPEC_TABLE = [
    ("Ciencia y tecnología", (15, 18)),
    ("Entretenimiento", (4,)),
    ("Deportes", (17,)),
    ("Comida y bebida", (5,)),
    ("Belleza y moda", (2,)),
    ("Compras", (16,)),
    ("Salud", (7,)),
    ("Viajes y transporte", (19,)),
    ("Mascotas y animales", (13,)),
    ("Negocios y finanzas", (3,)),
    ("Juegos", (6,)),
    ("Autos y vehículos", (1,)),
    ("Empleo y educación", (9,)),
    ("Clima", (20,)),
    ("Pasatiempos", (8,)),
]


def test_there_are_fifteen_topics_in_the_spec_order():
    assert [(topic.name, topic.category_ids) for topic in TOPICS] == SPEC_TABLE


def test_accepted_words_of_each_topic_from_the_spec():
    words = {topic.name: topic.words for topic in TOPICS}

    assert words["Ciencia y tecnología"] == ("tecnologia", "tech", "tecno", "ciencia")
    assert words["Autos y vehículos"] == ("autos", "carros", "motos", "vehiculos")
    assert words["Pasatiempos"] == ("pasatiempos", "hobbies")


def test_filler_words_are_exactly_the_spec_list():
    assert FILLER_WORDS == (
        "ideas", "idea", "y", "e", "o", "de", "del", "la", "las", "el", "los", "en", "con",
        "para", "mi", "mis", "negocio", "sobre", "incluye", "incluir", "tendencia",
        "tendencias", "tema", "temas", "seccion", "secciones", "solo", "quiero", "dame",
        "usando", "usar", "usa", "me", "por", "favor", "hoy",
    )  # fmt: skip


def test_politics_words():
    assert POLITICS_WORDS == ("politica", "gobierno", "noticias")


def test_no_accepted_word_belongs_to_two_topics():
    every_word = [word for topic in TOPICS for word in topic.words]

    assert len(every_word) == len(set(every_word))


def test_no_accepted_word_is_a_filler_or_politics_word():
    for topic in TOPICS:
        for word in topic.words:
            assert word not in FILLER_WORDS
            assert word not in POLITICS_WORDS


def test_accepted_words_have_no_accents_or_capitals():
    for topic in TOPICS:
        for word in topic.words:
            assert word == plain_text(word)


def test_each_visible_name_resolves_to_its_own_row():
    for topic in TOPICS:
        words = [word for word in plain_text(topic.name).split() if word not in FILLER_WORDS]
        owners = {other.name for other in TOPICS for word in words if word in other.words}

        assert owners == {topic.name}, topic.name
