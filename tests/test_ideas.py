"""Pruebas de la elección de ideas (C2, C3, C3b y C6 de la especificación 007).

Fixture: respuesta real capturada el 2026-12-02.
"""

from pathlib import Path

from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.domain.categories import BotCategory, classify
from tendencias_bot.domain.ideas import IDEAS_SIZE, pick_ideas
from tendencias_bot.domain.trend import Trend

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"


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

    assert terms(pick_ideas(trends)) == ["musica"]


def test_uncategorized_trends_are_excluded():
    trends = [Trend("sin categoria", 900, None), Trend("partido", 10, (17,))]

    assert terms(pick_ideas(trends)) == ["partido"]


def test_real_fixture_gives_one_trend_per_theme_in_volume_order():
    trends = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

    assert terms(pick_ideas(trends)) == [
        "barcelona - atlético madrid",
        "2 de diciembre",
        "locutor",
        "declaración",
        "puente",
    ]


def test_takes_the_highest_volume_trend_of_each_theme():
    trends = [Trend("bajo", 10, (17,)), Trend("alto", 500, (17,)), Trend("otro", 50, (4,))]

    assert terms(pick_ideas(trends)) == ["alto", "otro"]


def test_theme_is_the_first_google_number_and_emoji_category_is_separate():
    trends = [Trend("uno", 200, (8, 17)), Trend("dos", 100, (17,))]

    result = pick_ideas(trends)

    assert terms(result) == ["uno", "dos"]
    assert [classify(item) for item in result] == [BotCategory.SPORTS] * 2


def test_returns_at_most_five():
    trends = [Trend(f"t{number}", 100 - number, (number,)) for number in range(1, 9)]

    assert terms(pick_ideas(trends)) == ["t1", "t2", "t3", "t4", "t5"]


def test_returns_the_few_there_are_or_none():
    assert terms(pick_ideas([Trend("a", 5, (4,)), Trend("b", 9, (17,))])) == ["b", "a"]
    assert pick_ideas([]) == []
    assert pick_ideas([Trend("noticia", 5, (14,))]) == []


def test_ties_keep_google_order():
    trends = [Trend("primero", 100, (4,)), Trend("segundo", 100, (17,))]

    assert terms(pick_ideas(trends)) == ["primero", "segundo"]


def test_trends_without_volume_go_last():
    trends = [Trend("sin volumen", None, (4,)), Trend("con volumen", 1, (17,))]

    assert terms(pick_ideas(trends)) == ["con volumen", "sin volumen"]
