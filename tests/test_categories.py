"""Pruebas de clasificación y cobertura (C5, C6, C7, C8 de la especificación 001).

Fixture: respuesta real capturada el 2026-12-02.
"""

from pathlib import Path

import pytest

from tendencias_bot.adapters.google_trends import parse_trending_page
from tendencias_bot.domain.categories import BotCategory, classify, measure_coverage
from tendencias_bot.domain.trend import Trend

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"


def trend(ids):
    return Trend("termino", None, None if ids is None else tuple(ids))


@pytest.mark.parametrize(
    ("google_id", "expected"),
    [
        (14, BotCategory.NEWS_POLITICS),
        (10, BotCategory.NEWS_POLITICS),
        (17, BotCategory.SPORTS),
        (4, BotCategory.ENTERTAINMENT),
        (15, BotCategory.SCIENCE_TECH),
        (18, BotCategory.SCIENCE_TECH),
        (11, BotCategory.OTHERS),
        (5, BotCategory.OTHERS),
    ],
)
def test_each_google_id_goes_to_its_bot_category(google_id, expected):
    assert classify(trend([google_id])) == expected


@pytest.mark.parametrize(
    ("ids", "expected"),
    [
        ([17, 14], BotCategory.NEWS_POLITICS),
        ([5, 4], BotCategory.ENTERTAINMENT),
        ([5, 3], BotCategory.OTHERS),
    ],
)
def test_several_ids_go_to_one_category_by_priority(ids, expected):
    assert classify(trend(ids)) == expected


def test_others_are_ignored_when_another_id_is_in_a_known_category():
    assert classify(trend([11, 15])) == BotCategory.SCIENCE_TECH


def test_no_category_is_not_others():
    assert classify(trend(None)) is None


def test_coverage_counts_google_ids_and_reports_missing_categories_apart():
    trends = [trend([14]), trend([11]), trend([5]), trend(None)]

    coverage = measure_coverage(trends)

    assert (coverage.total, coverage.covered, coverage.uncategorized) == (4, 2, 1)
    assert coverage.percent == 50.0


def test_coverage_of_an_empty_list_is_zero():
    assert measure_coverage([]).percent == 0


def test_coverage_of_the_real_fixture():
    coverage = measure_coverage(parse_trending_page(FIXTURE.read_text(encoding="utf-8")))

    assert (coverage.total, coverage.covered, coverage.uncategorized) == (126, 121, 0)
