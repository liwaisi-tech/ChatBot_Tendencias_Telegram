"""Pruebas del resumen por categorías (C2, C3 y C4 de la especificación 002).

Fixture: respuesta real capturada el 2026-12-02.
"""

from pathlib import Path

from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.domain.categories import BotCategory
from tendencias_bot.domain.summary import TOP_SIZE, build_summary, category_trends, sort_by_volume
from tendencias_bot.domain.trend import Trend

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"

NEWS, SPORTS, ENTERTAINMENT, SCIENCE, OTHER = 14, 17, 4, 15, 5


def trend(term, volume=None, category=NEWS):
    return Trend(term, volume, None if category is None else (category,))


def terms(trends):
    return [item.term for item in trends]


def test_categories_come_in_the_fixed_order():
    summary = build_summary([])

    assert [item.category for item in summary.categories] == [
        BotCategory.NEWS_POLITICS,
        BotCategory.SPORTS,
        BotCategory.ENTERTAINMENT,
        BotCategory.SCIENCE_TECH,
    ]


def test_each_category_keeps_its_total_and_the_top_five_by_volume():
    trends = [trend(f"n{index}", index * 100) for index in range(1, 8)]
    trends.append(trend("gol", 500, SPORTS))

    summary = build_summary(trends)
    news, sports = summary.categories[0], summary.categories[1]

    assert TOP_SIZE == 5
    assert news.total == 7
    assert terms(news.top) == ["n7", "n6", "n5", "n4", "n3"]
    assert (sports.total, terms(sports.top)) == (1, ["gol"])


def test_ties_at_the_top_five_boundary_keep_the_google_order():
    trends = [trend("a", 100), trend("b", 100), trend("c", 100)]
    trends += [trend("d", 100), trend("e", 100), trend("f", 100), trend("g", 900)]

    news = build_summary(trends).categories[0]

    assert terms(news.top) == ["g", "a", "b", "c", "d"]


def test_a_trend_without_volume_ranks_last():
    trends = [trend("sin", None), trend("poco", 100), trend("mucho", 5000)]

    assert terms(build_summary(trends).categories[0].top) == ["mucho", "poco", "sin"]


def test_an_empty_category_has_total_zero_and_no_trends():
    summary = build_summary([trend("gol", 10, SPORTS)])
    entertainment = summary.categories[2]

    assert (entertainment.total, entertainment.top) == (0, ())


def test_others_are_all_sorted_and_counted():
    trends = [trend(f"o{index}", index, OTHER) for index in range(1, 9)]

    summary = build_summary(trends)

    assert len(summary.others) == 8
    assert terms(summary.others)[:3] == ["o8", "o7", "o6"]


def test_uncategorized_are_only_counted():
    trends = [trend("x", 10, None), trend("y", 20, None), trend("n", 5), trend("o", 5, OTHER)]

    summary = build_summary(trends)

    assert summary.uncategorized == 2
    assert summary.categories[0].total == 1
    assert terms(summary.others) == ["o"]


def test_summary_of_the_real_fixture_accounts_for_every_trend():
    trends = parse_trending_page(FIXTURE.read_text(encoding="utf-8"))

    summary = build_summary(trends)
    in_categories = sum(item.total for item in summary.categories)

    assert in_categories + len(summary.others) + summary.uncategorized == len(trends) == 126
    assert all(len(item.top) <= TOP_SIZE for item in summary.categories)
    assert any(item.total > 0 for item in summary.categories)


def test_category_trends_returns_every_trend_of_the_category_sorted_by_volume():
    trends = parse_trending_page(FIXTURE.read_bytes())

    result = category_trends(trends, BotCategory.SPORTS)

    assert len(result) == 68
    assert result == sort_by_volume(result)
    volumes = [-1 if item.volume is None else item.volume for item in result]
    assert volumes == sorted(volumes, reverse=True)


def test_category_trends_is_empty_when_the_category_has_no_trends():
    assert category_trends([trend("gol", 10, SPORTS)], BotCategory.SCIENCE_TECH) == []
