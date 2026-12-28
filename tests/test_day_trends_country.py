import urllib.error
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.capture_store import CaptureStore
from tendencias_bot.capture import run_capture
from tendencias_bot.day_trends import get_day_trends

BOGOTA = ZoneInfo("America/Bogota")
FIXTURES = Path(__file__).parent / "fixtures"
CAPTURE_DATE = "2026-12-27"
BROKEN = b"<html>sin datos</html>"


def page_of(country):
    return (FIXTURES / f"trends_internal_{country}_{CAPTURE_DATE}.html").read_bytes()


def rss_of(country):
    return (FIXTURES / f"trends_rss_{country}_{CAPTURE_DATE}.xml").read_bytes()


def terms_of(country):
    return {trend.term for trend in google_trends.parse_trending_page(page_of(country))}


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


class FakeGoogle:
    """Answers by address, for any country, and counts every request."""

    def __init__(self, **scripts):
        self.scripts = {}
        for country, (internal, rss) in scripts.items():
            self.scripts[google_trends.build_internal_request(country).full_url] = list(internal)
            self.scripts[google_trends.build_rss_request(country).full_url] = list(rss)
        self.requested = []

    def __call__(self, request, timeout=None):
        self.requested.append(request.full_url)
        step = self.scripts[request.full_url].pop(0)
        if isinstance(step, Exception):
            raise step
        return FakeResponse(step)


def geos(google):
    return [url.split("geo=")[1][:2] for url in google.requested]


def clock_at(day, hour=9):
    return lambda: datetime(2026, 12, day, hour, 0, tzinfo=BOGOTA)


def too_many_requests(country):
    url = google_trends.build_internal_request(country).full_url
    return urllib.error.HTTPError(url, 429, "Too Many", {}, None)


@pytest.fixture
def store(tmp_path):
    return CaptureStore(tmp_path / "tendencias.db")


def load(store, country, google, now):
    return get_day_trends(store, country, open_url=google, sleep=lambda seconds: None, now=now)


def test_the_fixtures_of_both_countries_have_different_trends():
    assert terms_of("CO") != terms_of("PE")
    assert terms_of("CO") - terms_of("PE")


def test_changing_country_the_same_day_queries_the_new_country_and_shows_its_trends(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(27))
    google = FakeGoogle(PE=([page_of("PE")], [rss_of("PE")]))

    result = load(store, "PE", google, clock_at(27))

    assert geos(google) == ["PE", "PE"]
    assert {trend.term for trend in result.trends} == terms_of("PE")
    assert not {trend.term for trend in result.trends} & (terms_of("CO") - terms_of("PE"))


def test_asking_again_for_the_same_country_makes_no_queries(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(27))
    load(store, "PE", FakeGoogle(PE=([page_of("PE")], [rss_of("PE")])), clock_at(27))
    google = FakeGoogle()

    result = load(store, "PE", google, clock_at(27, hour=15))

    assert google.requested == []
    assert {trend.term for trend in result.trends} == terms_of("PE")


def test_going_back_to_the_first_country_uses_its_cache(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(27))
    load(store, "PE", FakeGoogle(PE=([page_of("PE")], [rss_of("PE")])), clock_at(27))
    google = FakeGoogle()

    result = load(store, "CO", google, clock_at(27, hour=20))

    assert google.requested == []
    assert {trend.term for trend in result.trends} == terms_of("CO")


def seed_two_countries(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(26))
    load(store, "PE", FakeGoogle(PE=([page_of("PE")], [rss_of("PE")])), clock_at(26))


def test_when_the_download_fails_it_shows_the_last_capture_of_the_same_country(store):
    seed_two_countries(store)
    failing = FakeGoogle(PE=([too_many_requests("PE")], [too_many_requests("PE")]))

    result = load(store, "PE", failing, clock_at(27))

    assert result.data_date == date(2026, 12, 26)
    assert {trend.term for trend in result.trends} == terms_of("PE")
    assert not {trend.term for trend in result.trends} & (terms_of("CO") - terms_of("PE"))


def test_with_captures_only_from_another_country_there_is_nothing_to_show(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(26))
    failing = FakeGoogle(PE=([too_many_requests("PE")], [too_many_requests("PE")]))

    assert load(store, "PE", failing, clock_at(27)) is None


def test_a_changed_page_today_falls_back_to_the_same_country_and_never_to_another(store):
    seed_two_countries(store)
    load(store, "PE", FakeGoogle(PE=([BROKEN], [rss_of("PE")])), clock_at(27))

    result = load(store, "PE", FakeGoogle(), clock_at(27, hour=18))

    assert result.data_date == date(2026, 12, 26)
    assert {trend.term for trend in result.trends} == terms_of("PE")


def test_a_changed_page_today_with_only_another_country_saved_returns_none(store):
    load(store, "CO", FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])), clock_at(26))

    assert load(store, "PE", FakeGoogle(PE=([BROKEN], [rss_of("PE")])), clock_at(27)) is None


def test_a_429_for_one_country_does_not_block_the_other_the_same_day(store):
    limited = FakeGoogle(PE=([too_many_requests("PE")], [too_many_requests("PE")]))
    load(store, "PE", limited, clock_at(27))
    colombia = FakeGoogle(CO=([page_of("CO")], [rss_of("CO")]))

    result = load(store, "CO", colombia, clock_at(27, hour=10))

    assert geos(colombia) == ["CO", "CO"]
    assert {trend.term for trend in result.trends} == terms_of("CO")


def test_after_a_429_the_same_country_is_not_queried_again_that_day(store):
    limited = FakeGoogle(PE=([too_many_requests("PE")], [too_many_requests("PE")]))
    load(store, "PE", limited, clock_at(27))
    again = FakeGoogle()

    load(store, "PE", again, clock_at(27, hour=16))

    assert again.requested == []


def test_the_day_total_counts_the_queries_of_every_country(store):
    run_capture(store, "CO", open_url=FakeGoogle(CO=([page_of("CO")], [rss_of("CO")])),
                sleep=lambda seconds: None, now=clock_at(27))  # fmt: skip
    run_capture(store, "PE", open_url=FakeGoogle(PE=([page_of("PE")], [rss_of("PE")])),
                sleep=lambda seconds: None, now=clock_at(27))  # fmt: skip

    assert store.day_totals("2026-12-27") == (4, 4)
