"""Pruebas de lectura de la página de tendencias (C2, C8, C9 de la especificación 001).

Fixture: respuesta real capturada el 2026-12-02 (solo el bloque `ds:0`).
"""

import json
import re
from pathlib import Path

import pytest

from tendencias_bot.adapters.google_trends import StructureChanged, parse_trending_page
from tendencias_bot.domain.trend import Trend

FIXTURE = Path(__file__).parent / "fixtures" / "trends_internal_2026-12-02.html"
BLOCK = re.compile(
    r"(AF_initDataCallback\(\{key: 'ds:0', hash: '\d+', data:)(.*?)(, sideChannel: \{\}\}\);)", re.S
)


def load_html():
    return FIXTURE.read_text(encoding="utf-8")


def with_data(mutate):
    """Devuelve la página del fixture con los datos cambiados por `mutate`."""
    html = load_html()
    match = BLOCK.search(html)
    data = json.loads(match.group(2))
    mutate(data)
    replacement = match.group(1) + json.dumps(data) + match.group(3)
    return html[: match.start()] + replacement + html[match.end() :]


def test_fixture_is_parsed_into_126_trends():
    trends = parse_trending_page(load_html())

    assert len(trends) == 126
    assert all(isinstance(trend, Trend) for trend in trends)


def test_first_three_terms_match_the_capture():
    trends = parse_trending_page(load_html())

    assert [trend.term for trend in trends[:3]] == [
        "once caldas - medellín",
        "barcelona - atlético madrid",
        "real sociedad - real madrid",
    ]


def test_first_trend_has_volume_and_category():
    first = parse_trending_page(load_html())[0]

    assert first.volume == 100000
    assert first.category_ids == (17,)


def test_bytes_input_is_accepted():
    trends = parse_trending_page(load_html().encode("utf-8"))

    assert len(trends) == 126


def test_row_without_categories_position_is_no_category_not_other():
    def truncate(data):
        data[1][0] = data[1][0][:10]

    first = parse_trending_page(with_data(truncate))[0]

    assert first.category_ids is None
    assert first.category_ids != (11,)


@pytest.mark.parametrize("empty", [None, []])
def test_empty_categories_field_is_no_category(empty):
    def blank(data):
        data[1][0][10] = empty

    first = parse_trending_page(with_data(blank))[0]

    assert first.category_ids is None


def test_missing_ds0_block_raises_structure_changed():
    html = load_html().replace("key: 'ds:0'", "key: 'ds:9'")

    with pytest.raises(StructureChanged, match="ds:0"):
        parse_trending_page(html)


@pytest.mark.parametrize("bad_term", [None, 5, ""])
def test_term_not_at_position_0_raises_structure_changed(bad_term):
    def break_term(data):
        data[1][0][0] = bad_term

    with pytest.raises(StructureChanged, match="posición 0"):
        parse_trending_page(with_data(break_term))


@pytest.mark.parametrize("bad_categories", ["17", ["17"], [17, "x"]])
def test_categories_not_a_list_of_numbers_raises_structure_changed(bad_categories):
    def break_categories(data):
        data[1][0][10] = bad_categories

    with pytest.raises(StructureChanged, match="posición 10"):
        parse_trending_page(with_data(break_categories))


def test_rows_not_a_list_raises_structure_changed():
    def break_rows(data):
        data[1] = "no es una lista"

    with pytest.raises(StructureChanged, match="filas"):
        parse_trending_page(with_data(break_rows))
