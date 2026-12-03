import http.client
import json
import urllib.error
from urllib.parse import parse_qs

import pytest

from tendencias_bot.adapters import google_trends
from tendencias_bot.adapters.google_trends import (
    DownloadFailed,
    RateLimited,
    build_internal_request,
    build_rss_request,
    download,
)


class FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body


class FakeNetwork:
    """Plays a script: each item is a body (bytes) or an exception to raise."""

    def __init__(self, script):
        self.script = list(script)
        self.requests = []
        self.timeouts = []

    def __call__(self, request, timeout=None):
        self.requests.append(request)
        self.timeouts.append(timeout)
        step = self.script.pop(0)
        if isinstance(step, Exception):
            raise step
        return FakeResponse(step)


class FakeSleep:
    def __init__(self):
        self.calls = []

    def __call__(self, seconds):
        self.calls.append(seconds)


def network_error():
    return urllib.error.URLError("sin conexion")


def too_many_requests(url="https://example.test"):
    return urllib.error.HTTPError(url, 429, "Too Many Requests", {}, None)


def test_download_returns_body_and_one_request_when_it_works():
    network = FakeNetwork([b"example body"])

    body, http_requests = download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert body == b"example body"
    assert http_requests == 1


def test_download_retries_twice_with_growing_waits_then_works():
    network = FakeNetwork([network_error(), TimeoutError(), b"example body"])
    sleep = FakeSleep()

    body, http_requests = download(build_rss_request(), open_url=network, sleep=sleep)

    assert body == b"example body"
    assert http_requests == 3
    assert len(network.requests) == 3
    assert sleep.calls == [2, 4]


def test_download_fails_after_three_failed_attempts():
    network = FakeNetwork([network_error(), network_error(), TimeoutError()])
    sleep = FakeSleep()

    with pytest.raises(DownloadFailed):
        download(build_rss_request(), open_url=network, sleep=sleep)

    assert len(network.requests) == 3
    assert sleep.calls == [2, 4]


def test_download_does_not_retry_on_429():
    network = FakeNetwork([too_many_requests(), b"never reached"])
    sleep = FakeSleep()

    with pytest.raises(RateLimited):
        download(build_rss_request(), open_url=network, sleep=sleep)

    assert len(network.requests) == 1
    assert sleep.calls == []


def http_error(code):
    return urllib.error.HTTPError("https://example.test", code, "Error", {}, None)


def test_download_does_not_retry_on_4xx_other_than_429():
    network = FakeNetwork([http_error(403), b"never reached"])
    sleep = FakeSleep()

    with pytest.raises(DownloadFailed):
        download(build_rss_request(), open_url=network, sleep=sleep)

    assert len(network.requests) == 1
    assert sleep.calls == []


def test_download_retries_on_5xx_like_a_network_error():
    network = FakeNetwork([http_error(503), http_error(503), b"example body"])
    sleep = FakeSleep()

    body, http_requests = download(build_rss_request(), open_url=network, sleep=sleep)

    assert body == b"example body"
    assert http_requests == 3
    assert sleep.calls == [2, 4]


def test_download_passes_a_fifteen_second_timeout():
    network = FakeNetwork([b"example body"])

    download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert network.timeouts == [15]


def test_internal_request_is_a_post_with_rpc_id_and_the_h3_query():
    request = build_internal_request()

    assert request.get_method() == "POST"
    assert request.full_url == google_trends.INTERNAL_URL
    assert "rpcids=i0OFE" in request.full_url
    form = parse_qs(request.data.decode())
    assert "f.req" in form
    envelope = json.loads(form["f.req"][0])
    rpc_id, query_as_text = envelope[0][0][0], envelope[0][0][1]
    assert rpc_id == "i0OFE"
    assert isinstance(query_as_text, str)
    assert json.loads(query_as_text) == [None, None, "CO", 0, None, 24, 1]
    assert query_as_text == '[null,null,"CO",0,null,24,1]'


def test_internal_request_is_a_get_of_the_trending_page_for_colombia_last_24_hours():
    request = build_internal_request()

    assert request.get_method() == "GET"
    assert request.full_url == "https://trends.google.com/trending?geo=CO&hl=es-419&hours=24"
    assert request.data is None


def test_rss_request_uses_the_rss_url_with_get():
    request = build_rss_request()

    assert request.get_method() == "GET"
    assert request.full_url == google_trends.RSS_URL


@pytest.mark.parametrize("build", [build_internal_request, build_rss_request])
def test_requests_do_not_set_a_user_agent(build):
    headers = {name.lower() for name in build().headers}

    assert "user-agent" not in headers


DROPPED_CONNECTIONS = [
    http.client.RemoteDisconnected("cerrada"),
    ConnectionResetError(),
    http.client.IncompleteRead(b""),
]


@pytest.mark.parametrize("dropped", DROPPED_CONNECTIONS, ids=lambda error: type(error).__name__)
def test_download_retries_a_dropped_connection_and_then_works(dropped):
    network = FakeNetwork([dropped, dropped, b"example body"])
    sleep = FakeSleep()

    body, http_requests = download(build_rss_request(), open_url=network, sleep=sleep)

    assert body == b"example body"
    assert http_requests == 3
    assert sleep.calls == [2, 4]


@pytest.mark.parametrize("dropped", DROPPED_CONNECTIONS, ids=lambda error: type(error).__name__)
def test_download_fails_after_three_dropped_connections(dropped):
    network = FakeNetwork([dropped, dropped, dropped])

    with pytest.raises(DownloadFailed):
        download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert len(network.requests) == 3


def test_download_failed_reports_one_attempt_for_a_4xx():
    network = FakeNetwork([http_error(403)])

    with pytest.raises(DownloadFailed) as caught:
        download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert caught.value.attempts == 1


def test_download_failed_reports_three_attempts_after_three_network_errors():
    network = FakeNetwork([network_error(), network_error(), network_error()])

    with pytest.raises(DownloadFailed) as caught:
        download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert caught.value.attempts == 3


def test_rate_limited_reports_the_real_attempts_when_429_comes_after_a_retry():
    network = FakeNetwork([http_error(500), too_many_requests()])

    with pytest.raises(RateLimited) as caught:
        download(build_rss_request(), open_url=network, sleep=FakeSleep())

    assert caught.value.attempts == 2
