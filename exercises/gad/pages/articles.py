import re
from collections.abc import Callable
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import Locator, Page, Response, expect

from exercises.gad.pages.search import SearchControls
from exercises.gad.responses import matches_get


class ArticlesPage:
    """Work with the GAD article list on a caller-owned page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._search = SearchControls(page, "/api/articles")
        self.titles = page.get_by_test_id(re.compile(r"^article-\d+-title$"))
        self.current_page = page.get_by_test_id("current-page")
        self.page_size = page.get_by_test_id("per-page-select")

    def goto(self) -> None:
        self._page.goto("/articles.html", wait_until="domcontentloaded")

    def open_from_home(self) -> None:
        self._page.goto("/", wait_until="domcontentloaded")
        self._page.get_by_role("link").filter(
            has=self._page.get_by_role("heading", name="Articles", exact=True)
        ).click()
        expect(self._page).to_have_url(re.compile(r"/articles\.html$"))

    def search(self, query: str) -> Response:
        return self._search.submit(query)

    def open_creation_form(self) -> None:
        self._page.get_by_role("button", name="Add Article", exact=True).click()

    def publish(self, title: str, body: str) -> Response:
        self._page.get_by_test_id("title-input").fill(title)
        self._page.get_by_test_id("body-text").fill(body)
        endpoint = urljoin(self._page.url, "/api/articles")
        with self._page.expect_response(
            lambda response: response.request.method == "POST" and response.url == endpoint
        ) as creation:
            self._page.get_by_test_id("save").click()
        return creation.value

    def article_card(self, article_id: int) -> Locator:
        return self._page.get_by_test_id(f"article-{article_id}")

    def article_link(self, title: str, *, article_id: int | None = None) -> Locator:
        if article_id is not None:
            return self.article_card(article_id).get_by_role("link", name=title, exact=True)
        return self._page.get_by_role("link", name=title, exact=True)

    def select_page_size(self, page_size: int) -> Response:
        return self._change_page(1, page_size, lambda: self.page_size.select_option(str(page_size)))

    def next_page(self, expected_page: int, *, page_size: int) -> Response:
        return self._change_page(expected_page, page_size, self._page.get_by_test_id("next-button").click)

    def previous_page(self, expected_page: int, *, page_size: int) -> Response:
        return self._change_page(expected_page, page_size, self._page.get_by_test_id("prev-button").click)

    def _change_page(self, page_number: int, page_size: int, action: Callable[[], object]) -> Response:
        origin = urlsplit(self._page.url)
        with self._page.expect_response(
            lambda response: matches_get(
                response, origin, "/api/articles",
                _page=str(page_number), _limit=str(page_size), _sort="date", _order="DESC",
            )
        ) as pagination:
            action()
        return pagination.value
