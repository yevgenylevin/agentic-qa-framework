import re
from urllib.parse import urlsplit

from playwright.sync_api import Locator, Page, Response, expect

from exercises.gad.responses import matches_get


class ArticlesPage:
    """Navigate and search the GAD article list using a caller-owned page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._search_input = page.get_by_test_id("search-input")
        self._search_button = page.get_by_test_id("search-button")

    def goto(self) -> None:
        self._page.goto("/articles.html", wait_until="domcontentloaded")

    def open_from_home(self) -> None:
        self._page.goto("/", wait_until="domcontentloaded")
        self._page.get_by_role("link").filter(
            has=self._page.get_by_role("heading", name="Articles", exact=True)
        ).click()
        expect(self._page).to_have_url(re.compile(r"/articles\.html$"))

    def search(self, query: str) -> Response:
        origin = urlsplit(self._page.url)
        self._search_input.fill(query)
        with self._page.expect_response(
            lambda response: matches_get(response, origin, "/api/articles", q=query)
        ) as search:
            self._search_button.click()
        return search.value

    def article_card(self, article_id: int) -> Locator:
        return self._page.get_by_test_id(f"article-{article_id}")

    def article_link(self, title: str, *, article_id: int | None = None) -> Locator:
        if article_id is not None:
            return self.article_card(article_id).get_by_role("link", name=title, exact=True)
        return self._page.get_by_role("link", name=title, exact=True)
