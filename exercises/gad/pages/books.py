from urllib.parse import urlsplit

from playwright.sync_api import Locator, Page, Response

from exercises.gad.pages.search import SearchControls
from exercises.gad.responses import matches_get


class BooksPage:
    """Work with the GAD Book Shop catalog on a caller-owned page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._search = SearchControls(page, "/api/books")
        # Catalog cards and the details panel have no test IDs or named landmarks.
        self._cards = page.locator("#books-container .book-card")
        self.titles = self._cards.get_by_role("heading", level=4)
        self.details = page.locator("#book-details-placeholder")

    def goto(self) -> None:
        self._page.goto("/book-shop/books.html", wait_until="domcontentloaded")

    def search(self, query: str) -> Response:
        return self._search.submit(query)

    def sort_title_ascending(self, query: str) -> Response:
        origin = urlsplit(self._page.url)
        with self._page.expect_response(
            lambda response: matches_get(
                response, origin, "/api/books", q=query, _sort="title", _order="ASC"
            )
        ) as sort:
            self._page.get_by_test_id("sorting-select").select_option("title ASC")
        return sort.value

    def book_card(self, title: str) -> Locator:
        return self._cards.filter(has=self._page.get_by_role("heading", name=title, exact=True))

    def book_heading(self, title: str) -> Locator:
        return self.book_card(title).get_by_role("heading", name=title, exact=True)

    def open_book(self, title: str, book_id: int) -> Response:
        origin = urlsplit(self._page.url)
        # GAD uses the heading as the click target for opening book details.
        with self._page.expect_response(
            lambda response: matches_get(response, origin, f"/api/books/{book_id}")
        ) as detail:
            self.book_heading(title).click()
        return detail.value
