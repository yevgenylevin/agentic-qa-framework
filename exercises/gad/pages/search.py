from urllib.parse import urlsplit

from playwright.sync_api import Page, Response

from exercises.gad.responses import expect_get_response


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
        return expect_get_response(
            self._page, origin, self._api_path, self._button.click, q=query,
        )
