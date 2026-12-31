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
