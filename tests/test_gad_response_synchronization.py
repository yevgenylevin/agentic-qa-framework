from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from exercises.gad.pages.search import SearchControls
from exercises.gad.responses import expect_get_response, matches_get


ORIGIN = urlsplit("http://127.0.0.1:48001/articles.html")
PATH = "/api/articles"
URL = "http://127.0.0.1:48001/api/articles"


def response(url, *, method="GET", status=200):
    return SimpleNamespace(
        request=SimpleNamespace(url=url, method=method),
        status=status,
    )


@pytest.mark.parametrize(
    "url,method,status,expected",
    [
        (URL + "?q=Python&extra=1", "GET", 200, True),
        (URL + "?q=Python", "POST", 200, False),
        (URL + "?q=Python", "GET", 503, False),
        (URL.replace("http:", "https:") + "?q=Python", "GET", 200, False),
        (URL.replace("48001", "48002") + "?q=Python", "GET", 200, False),
        (URL.replace("articles", "books") + "?q=Python", "GET", 200, False),
        (URL, "GET", 200, False),
        (URL + "?q=Java", "GET", 200, False),
        (URL + "?q=Python&q=Python", "GET", 200, False),
    ],
)
def test_get_response_matching(url, method, status, expected):
    assert matches_get(
        response(url, method=method, status=status),
        ORIGIN, PATH, q="Python",
    ) is expected


def test_expectation_is_registered_before_action():
    events = []
    expected = response(URL + "?q=Python")
    page = Mock()

    @contextmanager
    def expectation(predicate):
        events.append("registered")
        assert not predicate(response(URL + "?q=Java"))
        assert predicate(expected)
        yield SimpleNamespace(value=expected)
        events.append("completed")

    page.expect_response.side_effect = expectation

    def action():
        events.append("action")

    result = expect_get_response(
        page, ORIGIN, PATH, action, q="Python",
    )

    assert result is expected
    assert events == ["registered", "action", "completed"]
    page.expect_response.assert_called_once()


def test_action_failure_is_propagated():
    page = MagicMock()
    failure = RuntimeError("synthetic action failure")
    action = Mock(side_effect=failure)

    with pytest.raises(RuntimeError) as caught:
        expect_get_response(page, ORIGIN, PATH, action)

    assert caught.value is failure
    action.assert_called_once()


def test_response_timeout_is_propagated():
    page = MagicMock()
    failure = PlaywrightTimeoutError("synthetic response timeout")
    page.expect_response.return_value.__exit__.side_effect = failure
    action = Mock()

    with pytest.raises(PlaywrightTimeoutError) as caught:
        expect_get_response(page, ORIGIN, PATH, action)

    assert caught.value is failure
    action.assert_called_once()


def test_search_preserves_origin_and_action_order():
    page = Mock()
    page.url = ORIGIN.geturl()
    search_input = Mock()
    search_button = Mock()
    events = []
    expected = response(URL + "?q=Python")

    page.get_by_test_id.side_effect = {
        "search-input": search_input,
        "search-button": search_button,
    }.__getitem__

    def fill(query):
        assert query == "Python"
        events.append("fill")
        page.url = "http://127.0.0.1:48002/articles.html"

    @contextmanager
    def expectation(predicate):
        events.append("registered")
        assert predicate(expected)
        yield SimpleNamespace(value=expected)

    search_input.fill.side_effect = fill
    search_button.click.side_effect = lambda: events.append("click")
    page.expect_response.side_effect = expectation

    controls = SearchControls(page, PATH)

    assert controls.submit("Python") is expected
    assert events == ["fill", "registered", "click"]
