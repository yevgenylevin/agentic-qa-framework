from collections.abc import Callable, Iterator
from contextlib import contextmanager
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import Page, Request, Route, expect

from exercises.gad.pages.articles import ArticlesPage


PREVIOUS_TITLE = "Myth: Testing can be done by anyone"
SEARCH_TITLE = "Myth: Testing is only for finding bugs"
SEARCH_PARAMS = {
    "_limit": ["6"], "_page": ["1"], "_sort": ["date"], "_order": ["DESC"], "q": [SEARCH_TITLE],
}


@pytest.fixture
def articles_with_previous_result(guest_page: Page) -> ArticlesPage:
    articles = ArticlesPage(guest_page)
    articles.goto()
    expect(articles.article_link(PREVIOUS_TITLE)).to_be_visible()
    articles.search(PREVIOUS_TITLE)
    expect(articles.titles).to_have_text([PREVIOUS_TITLE])
    return articles


@contextmanager
def _intercept_search(
    page: Page, base_url: str, handle: Callable[[Route], None],
) -> Iterator[Callable[[Request], bool]]:
    endpoint = f"{base_url}/api/articles"

    def matches_url(url: str) -> bool:
        parts = urlsplit(url)
        return (
            parts._replace(query="").geturl() == endpoint
            and parse_qs(parts.query, keep_blank_values=True) == SEARCH_PARAMS
        )

    def matches_request(request: Request) -> bool:
        return request.method == "GET" and matches_url(request.url)

    def intercept(route: Route) -> None:
        if matches_request(route.request):
            handle(route)
        else:
            # Page routes take priority. Fall through to the context's local-only guard.
            route.fallback()

    page.route(matches_url, intercept)
    try:
        yield matches_request
    finally:
        page.unroute(matches_url, intercept)


def _submit_faulted_search(page: Page) -> None:
    # ArticlesPage.search waits for HTTP 200, so observe failure events separately.
    page.get_by_test_id("search-input").fill(SEARCH_TITLE)
    # WebKit's Playwright pageerror reports a generic unhandled rejection.
    page.evaluate("""() => {
        window.gadSearchRejection = null;
        window.addEventListener("unhandledrejection", event => {
            window.gadSearchRejection = event.reason?.name ?? "unknown";
        }, { once: true });
    }""")
    page.get_by_test_id("search-button").click()


def _expect_search_rejection(page: Page) -> None:
    rejection = page.wait_for_function("() => window.gadSearchRejection", timeout=5000)
    assert rejection.json_value() == "TypeError"


def test_mocked_article_search_renders_controlled_data_without_persisting_it(
    guest_page: Page, gad_environment, articles_with_previous_result: ArticlesPage,
):
    articles = articles_with_previous_result
    before = gad_environment.database_fingerprint(timeout=5)
    with gad_environment.client() as api, api.get("/api/articles", params={"title": SEARCH_TITLE}) as response:
        assert response.status_code == 200
        (genuine,) = response.json()

    mock_article = {
        "id": 990123,
        "title": f"{SEARCH_TITLE} (synthetic)",
        "body": "Controlled article preview.",
        "user_id": genuine["user_id"],
        "date": "2026-12-01T00:00:00.000Z",
        "image": "",
    }

    def mock_search(route: Route) -> None:
        route.fulfill(status=200, headers={"X-Total-Count": "1"}, json=[mock_article])

    with _intercept_search(guest_page, gad_environment.base_url, mock_search) as matches_request:
        mocked = articles.search(SEARCH_TITLE)
        assert matches_request(mocked.request)
        assert mocked.json() == [mock_article]
        expect(articles.titles).to_have_text([mock_article["title"]])
        card = articles.article_card(mock_article["id"])
        expect(card).to_be_visible()
        expect(card.get_by_test_id(f"article-{mock_article['id']}-body")).to_have_text(
            "Controlled article preview. (...)"
        )

    recovered = articles.search(SEARCH_TITLE)
    assert matches_request(recovered.request)
    (result,) = recovered.json()
    assert result["id"] == genuine["id"]
    expect(articles.titles).to_have_text([SEARCH_TITLE])
    expect(articles.article_card(genuine["id"])).to_be_visible()
    expect(card).to_have_count(0)

    with gad_environment.client() as api, api.get(
        "/api/articles", params={"title": mock_article["title"]},
    ) as response:
        assert response.status_code == 200
        assert response.json() == []
    assert gad_environment.database_fingerprint(timeout=5) == before


def test_article_search_503_characterization_preserves_stale_results_and_can_recover(
    guest_page: Page, gad_environment, articles_with_previous_result: ArticlesPage,
):
    articles = articles_with_previous_result

    def unavailable(route: Route) -> None:
        route.fulfill(status=503, json={"error": {"message": "Synthetic service unavailable"}})

    with _intercept_search(guest_page, gad_environment.base_url, unavailable) as matches_request:
        with guest_page.expect_event("requestfinished", matches_request) as finished:
            _submit_faulted_search(guest_page)

        request = finished.value
        response = request.response()
        assert response is not None and response.status == 503
        assert request.failure is None
        # Characterize the missing error handling in pinned GAD v2.9.0.
        _expect_search_rejection(guest_page)
        expect(articles.titles).to_have_text([PREVIOUS_TITLE])
        expect(articles.article_link(PREVIOUS_TITLE)).to_be_visible()
        expect(guest_page.get_by_test_id("alert-popup")).to_be_empty()
        expect(guest_page.get_by_test_id("no-results")).to_have_count(0)

    recovered = articles.search(SEARCH_TITLE)
    assert matches_request(recovered.request)
    expect(articles.titles).to_have_text([SEARCH_TITLE])


def test_article_search_abort_characterization_preserves_stale_results_and_can_recover(
    guest_page: Page, gad_environment, articles_with_previous_result: ArticlesPage,
):
    articles = articles_with_previous_result

    with _intercept_search(guest_page, gad_environment.base_url, Route.abort) as matches_request:
        with guest_page.expect_event("requestfailed", matches_request) as failed:
            _submit_faulted_search(guest_page)

        request = failed.value
        assert request.failure is not None
        assert request.response() is None
        # The rejected fetch leaves the previous result without failure feedback.
        _expect_search_rejection(guest_page)
        expect(articles.titles).to_have_text([PREVIOUS_TITLE])
        expect(articles.article_link(PREVIOUS_TITLE)).to_be_visible()
        expect(guest_page.get_by_test_id("alert-popup")).to_be_empty()
        expect(guest_page.get_by_test_id("no-results")).to_have_count(0)

    recovered = articles.search(SEARCH_TITLE)
    assert matches_request(recovered.request)
    expect(articles.titles).to_have_text([SEARCH_TITLE])
