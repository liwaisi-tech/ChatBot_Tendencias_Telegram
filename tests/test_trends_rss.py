"""Pruebas de lectura del RSS de Google Trends (C13 de la especificación 001).

Fixture: respuesta real capturada el 2026-12-02.
"""

from pathlib import Path

import pytest

from tendencias_bot.adapters.google_trends import StructureChanged, parse_trends_rss

FIXTURE = Path(__file__).parent / "fixtures" / "trends_rss_2026-12-02.xml"


def load_xml():
    return FIXTURE.read_text(encoding="utf-8")


def test_fixture_is_parsed_into_10_trends_with_volume_and_headlines():
    trends = parse_trends_rss(load_xml())

    assert len(trends) == 10
    first = trends[0]
    assert first.term == "medellín hoy"
    assert first.volume == 100
    assert len(first.headlines) == 3
    assert first.headlines[0].source == "El Colombiano"
    assert first.headlines[0].url.startswith("https://www.elcolombiano.com/")
    assert sum(len(trend.headlines) for trend in trends) == 30


def test_rss_has_no_category_so_category_ids_is_none():
    trends = parse_trends_rss(load_xml())

    assert all(trend.category_ids is None for trend in trends)


def test_bytes_are_accepted():
    assert len(parse_trends_rss(load_xml().encode("utf-8"))) == 10


def test_broken_xml_fails_clearly():
    with pytest.raises(StructureChanged):
        parse_trends_rss("<rss><channel>")


def test_missing_channel_fails_clearly():
    with pytest.raises(StructureChanged, match="channel"):
        parse_trends_rss("<rss></rss>")


def test_item_without_title_fails_mentioning_title():
    xml = load_xml().replace("<title>medellín hoy</title>", "", 1)

    with pytest.raises(StructureChanged, match="título"):
        parse_trends_rss(xml)


def test_news_item_without_url_fails_mentioning_the_tag():
    xml = load_xml().replace("ht:news_item_url", "ht:news_item_enlace")

    with pytest.raises(StructureChanged, match="news_item_url"):
        parse_trends_rss(xml)


def test_missing_or_unreadable_volume_is_none():
    xml = load_xml().replace("<ht:approx_traffic>100+</ht:approx_traffic>", "", 1)
    xml = xml.replace(
        "<ht:approx_traffic>200+</ht:approx_traffic>",
        "<ht:approx_traffic>mucho</ht:approx_traffic>",
        1,
    )

    volumes = [trend.volume for trend in parse_trends_rss(xml)]

    assert volumes[0] is None
    assert None in volumes[1:] or volumes[1] is None
