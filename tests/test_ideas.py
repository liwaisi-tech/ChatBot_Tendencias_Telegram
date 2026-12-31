"""Pruebas de la elección de ideas (C2, C2b, C3, C3b y C6 de la especificación 007).

Fixtures: respuesta real capturada el 2026-12-02 y la captura de la noche del 2026-12-27 (CO).
"""

from pathlib import Path

from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.ideas import IDEAS_SIZE, pick_ideas
from tendencias_bot.domain.summary import build_summary, category_trends
from tendencias_bot.domain.trend import Trend
from tendencias_bot.messages import find_trend
from tendencias_bot.palabras_fuera import BLOCKED_WORDS
from tendencias_bot.temas import TOPICS

FIXTURES = Path(__file__).parent / "fixtures"
FIXTURE = FIXTURES / "trends_internal_2026-12-02.html"
EVENING_FIXTURE = FIXTURES / "trends_internal_CO_2026-12-27_noche.html"


def terms(trends):
    return [item.term for item in trends]


def test_ideas_size_is_five():
    assert IDEAS_SIZE == 5


def test_news_and_politics_trends_never_appear_even_with_other_ids():
    trends = [
        Trend("noticia", 900, (14,)),
        Trend("politica", 800, (10,)),
        Trend("mezcla uno", 700, (10, 14)),
        Trend("mezcla dos", 600, (4, 10)),
        Trend("musica", 100, (4,)),
    ]

    assert terms(pick_ideas(trends, ())) == ["musica"]


def test_uncategorized_trends_are_excluded():
    trends = [Trend("sin categoria", 900, None), Trend("partido", 10, (17,))]

    assert terms(pick_ideas(trends, ())) == ["partido"]


def test_real_fixture_gives_one_trend_per_theme_in_volume_order():
    trends = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

    assert terms(pick_ideas(trends, BLOCKED_WORDS)) == [
        "barcelona - atlético madrid",
        "2 de diciembre",
        "locutor",
        "declaración",
        "puente",
    ]


def test_takes_the_highest_volume_trend_of_each_theme():
    trends = [Trend("bajo", 10, (17,)), Trend("alto", 500, (17,)), Trend("otro", 50, (4,))]

    assert terms(pick_ideas(trends, ())) == ["alto", "otro"]


def test_theme_is_the_first_google_number_and_emoji_category_is_separate():
    trends = [Trend("uno", 200, (8, 17)), Trend("dos", 100, (17,))]

    result = pick_ideas(trends, ())

    assert terms(result) == ["uno", "dos"]
    assert [classify(item) for item in result] == [BotCategory.SPORTS] * 2


def test_returns_at_most_five():
    trends = [Trend(f"t{number}", 100 - number, (number,)) for number in range(1, 9)]

    assert terms(pick_ideas(trends, ())) == ["t1", "t2", "t3", "t4", "t5"]


def test_returns_the_few_there_are_or_none():
    assert terms(pick_ideas([Trend("a", 5, (4,)), Trend("b", 9, (17,))], ())) == ["b", "a"]
    assert pick_ideas([], ()) == []
    assert pick_ideas([Trend("noticia", 5, (14,))], ()) == []


def test_ties_keep_google_order():
    trends = [Trend("primero", 100, (4,)), Trend("segundo", 100, (17,))]

    assert terms(pick_ideas(trends, ())) == ["primero", "segundo"]


def test_trends_without_volume_go_last():
    trends = [Trend("sin volumen", None, (4,)), Trend("con volumen", 1, (17,))]

    assert terms(pick_ideas(trends, ())) == ["con volumen", "sin volumen"]


def test_blocked_word_excludes_whole_words_ignoring_case_and_accents():
    trends = [
        Trend("Decreto", 900, (1,)),
        Trend("decreto 1234", 800, (2,)),
        Trend("HEZBOLA", 700, (3,)),
        Trend("presidente petro", 600, (5,)),
        Trend("musica", 100, (4,)),
    ]

    assert terms(pick_ideas(trends, ("decreto", "hezbolá", "presidente"))) == ["musica"]


def test_blocked_word_does_not_match_inside_another_word():
    trends = [Trend("decretos nuevos", 900, (1,)), Trend("indecreto", 800, (2,))]

    assert terms(pick_ideas(trends, ("decreto",))) == ["decretos nuevos", "indecreto"]


def test_excluded_trend_does_not_take_its_theme():
    trends = [Trend("decreto", 900, (3,)), Trend("tienda", 100, (3,))]

    assert terms(pick_ideas(trends, ("decreto",))) == ["tienda"]


def test_evening_capture_of_dec_27_keeps_decreto_and_hezbola_out():
    trends = parse_trending_page(EVENING_FIXTURE.read_text(encoding="utf-8"))

    assert terms(pick_ideas(trends, BLOCKED_WORDS)) == [
        "crystal palace - arsenal",
        "loteria de boyaca 26 de diciembre 2026",
        "servicio geológico colombiano",
        "aeropuerto internacional el dorado",
        "iphone",
    ]


def test_initial_blocked_words_list():
    assert BLOCKED_WORDS == (
        "decreto",
        "hezbolá",
        "presidente",
        "presidenta",
        "congreso",
        "senado",
        "elecciones",
        "ministro",
        "ministra",
        "gobierno",
        "guerra",
        "reforma",
    )


def test_blank_words_in_the_list_are_ignored():
    trends = [
        Trend("crystal palace - arsenal", 900, (17,)),
        Trend("decreto", 800, (3,)),
        Trend("musica", 100, (4,)),
    ]

    result = terms(pick_ideas(trends, ("decreto", "", " ")))

    assert result == ["crystal palace - arsenal", "musica"]


def test_summary_detail_and_search_by_name_ignore_the_list():
    trends = parse_trending_page(EVENING_FIXTURE.read_text(encoding="utf-8"))

    summary = build_summary(trends)

    assert "decreto" in terms(summary.others)
    assert "hezbolá" in terms(category_trends(trends, BotCategory.OTHERS))
    assert find_trend("decreto", trends).term == "decreto"


# --- Ideas por temas (spec 007-mejora, C4, C5 y C6) ---

CO_FIXTURE = FIXTURES / "trends_internal_CO_2026-12-27.html"
MX_FIXTURE = FIXTURES / "trends_internal_MX_2026-12-31.html"


def topic_ids(*names):
    """Los números de Google de cada tema pedido, en el orden en que se escribieron."""
    by_name = {topic.name: topic.category_ids for topic in TOPICS}
    return [by_name[name] for name in names]


def co_trends():
    return parse_trending_page(CO_FIXTURE.read_text(encoding="utf-8"))


def test_topics_none_is_the_same_as_before():
    trends = [Trend("uno", 200, (8, 17)), Trend("dos", 100, (17,)), Trend("tres", 50, (4,))]

    assert pick_ideas(trends, (), None) == pick_ideas(trends, ())
    assert terms(pick_ideas(trends, (), None)) == ["uno", "dos", "tres"]


def test_topic_matches_a_category_in_any_position():
    trends = [Trend("primero", 10, (17, 4)), Trend("segundo", 20, (4, 17)), Trend("otro", 99, (7,))]

    assert terms(pick_ideas(trends, (), [(17,)])) == ["segundo", "primero"]


def test_only_eligible_trends_are_picked_with_topics():
    trends = [
        Trend("noticia", 900, (17, 14)),
        Trend("sin categoria", 800, None),
        Trend("decreto de deporte", 700, (17,)),
        Trend("partido", 10, (17,)),
    ]

    assert terms(pick_ideas(trends, ("decreto",), [(17,)])) == ["partido"]


def test_turns_follow_the_order_the_topics_were_written():
    trends = [
        Trend("deporte alto", 100, (17,)),
        Trend("deporte medio", 90, (17,)),
        Trend("musica baja", 10, (4,)),
        Trend("musica media", 20, (4,)),
        Trend("deporte bajo", 5, (17,)),
        Trend("musica alta", 30, (4,)),
    ]

    # Turnos: deporte alto, musica alta, deporte medio, musica media, deporte bajo.
    assert terms(pick_ideas(trends, (), [(17,), (4,)])) == [
        "deporte alto",
        "deporte medio",
        "musica alta",
        "musica media",
        "deporte bajo",
    ]


def test_first_topic_written_gets_the_last_slot():
    trends = [Trend(f"a{n}", 100 - n, (17,)) for n in range(3)]
    trends += [Trend(f"b{n}", 50 - n, (4,)) for n in range(3)]

    first_a = terms(pick_ideas(trends, (), [(17,), (4,)]))
    first_b = terms(pick_ideas(trends, (), [(4,), (17,)]))

    assert first_a == ["a0", "a1", "a2", "b0", "b1"]
    assert first_b == ["a0", "a1", "b0", "b1", "b2"]


def test_a_trend_in_two_topics_comes_out_once():
    trends = [
        Trend("doble", 100, (6, 18)),
        Trend("tecnologia", 50, (15,)),
        Trend("juego", 10, (6,)),
    ]

    result = pick_ideas(trends, (), [(15, 18), (6,)])

    assert terms(result) == ["doble", "tecnologia", "juego"]


def test_an_exhausted_topic_loses_its_turn():
    trends = [
        Trend("d1", 100, (17,)),
        Trend("d2", 90, (17,)),
        Trend("d3", 80, (17,)),
        Trend("m1", 10, (4,)),
    ]

    assert terms(pick_ideas(trends, (), [(4,), (17,)])) == ["d1", "d2", "d3", "m1"]


def test_one_topic_gives_up_to_five():
    trends = [Trend(f"t{n}", 100 - n, (17,)) for n in range(8)]

    assert terms(pick_ideas(trends, (), [(17,)])) == ["t0", "t1", "t2", "t3", "t4"]


def test_topics_do_not_fill_up_with_other_themes():
    trends = [Trend("deporte", 100, (17,)), Trend("musica", 90, (4,))]

    assert terms(pick_ideas(trends, (), [(17,)])) == ["deporte"]


def test_display_order_is_volume_then_google_order_and_no_volume_last():
    trends = [
        Trend("sin volumen", None, (17,)),
        Trend("empate uno", 50, (4,)),
        Trend("alto", 90, (17,)),
        Trend("empate dos", 50, (4,)),
    ]

    result = pick_ideas(trends, (), [(17,), (4,)])

    assert terms(result) == ["alto", "empate uno", "empate dos", "sin volumen"]


def test_c5_example_sports_and_entertainment():
    result = pick_ideas(co_trends(), BLOCKED_WORDS, topic_ids("Deportes", "Entretenimiento"))

    assert terms(result) == [
        "crystal palace - arsenal",
        "al-nassr - al wasl",
        "manchester united - nottingham forest",
        "super concierto feria de cali 2026",
        "lindsay lohan",
    ]


def test_c5_example_entertainment_alone():
    result = pick_ideas(co_trends(), BLOCKED_WORDS, topic_ids("Entretenimiento"))

    assert terms(result) == [
        "super concierto feria de cali 2026",
        "lindsay lohan",
        "serginho",
        "johnny galecki",
        "bobby cruz",
    ]


def test_c5_example_technology_and_games_with_a_trend_in_both():
    result = pick_ideas(co_trends(), BLOCKED_WORDS, topic_ids("Ciencia y tecnología", "Juegos"))

    assert terms(result) == [
        "lotería de medellín 26 de diciembre del 2026",
        "loteria de boyaca 26 de diciembre 2026",
        "iphone",
        "el tiempo",
        "playstation",
    ]


def test_c6_food_alone_gives_nothing_that_day():
    assert pick_ideas(co_trends(), BLOCKED_WORDS, topic_ids("Comida y bebida")) == []


def test_c6_health_and_cars_give_two_without_filling():
    result = pick_ideas(co_trends(), BLOCKED_WORDS, topic_ids("Salud", "Autos y vehículos"))

    assert terms(result) == ["juan fernando quintero", "mers cov"]


def test_c4_a_trend_whose_first_number_is_another_theme_still_counts():
    trends = parse_trending_page(MX_FIXTURE.read_text(encoding="utf-8"))
    soriana = next(item for item in trends if item.term == "ofertas soriana")

    assert soriana.category_ids == (5, 3, 16)
    assert soriana in pick_ideas(trends, BLOCKED_WORDS, topic_ids("Comida y bebida"))
    assert soriana in pick_ideas(trends, BLOCKED_WORDS, topic_ids("Compras"))
