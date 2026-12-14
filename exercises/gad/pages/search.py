from urllib.parse import urlsplit

from playwright.sync_api import Page, Response

from exercises.gad.responses import matches_get


class SearchControls:
    """Submit a query using the shared GAD article and catalog controls."""

    def __init__(self, page: Page, api_path: str) -> None:
        self._page = page
        self._api_path = api_path
        self._input = page.get_by_test_id("search-input")
        self._button = page.get_by_test_id("search-button")

    def submit(self, query: str) -> Response:
        origin = urlsplit(self._page.url)
        self._input.fill(query)
        with self._page.expect_response(
            lambda response: matches_get(response, origin, self._api_path, q=query)
        ) as search:
            self._button.click()
        return search.value
