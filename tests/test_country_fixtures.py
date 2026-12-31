from pathlib import Path

import pytest

from tendencias_bot.adapters import google_trends

FIXTURES = Path(__file__).parent / "fixtures"
CAPTURE_DATES = {
    "CO": "2026-12-27",
    "PE": "2026-12-27",
    "CL": "2026-12-27",
    "VE": "2026-12-27",
    "AR": "2026-12-27",
    "MX": "2026-12-31",
}
COUNTRIES = tuple(CAPTURE_DATES)


@pytest.mark.parametrize("country", COUNTRIES)
def test_each_country_page_has_trends_and_some_with_google_category(country):
    page = (FIXTURES / f"trends_internal_{country}_{CAPTURE_DATES[country]}.html").read_bytes()

    trends = google_trends.parse_trending_page(page)

    assert len(trends) >= 1
    assert any(trend.category_ids for trend in trends)


@pytest.mark.parametrize("country", COUNTRIES)
def test_each_country_rss_has_at_least_one_item(country):
    feed = (FIXTURES / f"trends_rss_{country}_{CAPTURE_DATES[country]}.xml").read_bytes()

    assert len(google_trends.parse_trends_rss(feed)) >= 1


def test_a_page_without_the_ds0_block_still_fails_with_the_clear_error():
    with pytest.raises(google_trends.StructureChanged):
        google_trends.parse_trending_page(b"<html>sin datos</html>")
