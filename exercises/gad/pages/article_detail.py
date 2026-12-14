import re
from urllib.parse import urljoin

from playwright.sync_api import Dialog, Download, Page, Response


class ArticleDetailPage:
    """Work with an article's details and author controls on a caller-owned page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self.title = page.get_by_test_id("article-title")
        self.body = page.get_by_test_id("article-body")
        self.edit_title = page.get_by_test_id("title-input")
        self.edit_body = page.get_by_test_id("body-input")
        self._delete = page.get_by_test_id("delete")

    @staticmethod
    def url_pattern(article_id: int, *, allow_creation_message: bool = False) -> re.Pattern[str]:
        creation_message = r"(?:&msg=Article%20was%20created)?" if allow_creation_message else ""
        return re.compile(rf"/article\.html\?id={article_id}{creation_message}$")

    def open_editor(self) -> None:
        self._page.get_by_test_id("edit").click()

    def update(self, article_id: int, title: str, body: str) -> Response:
        self.edit_title.fill(title)
        self.edit_body.fill(body)
        endpoint = urljoin(self._page.url, f"/api/articles/{article_id}")
        with self._page.expect_response(
            lambda response: response.request.method == "PUT" and response.url == endpoint
        ) as update:
            self._page.get_by_test_id("update").click()
        return update.value

    def dismiss_deletion(self) -> Dialog:
        self._page.once("dialog", lambda dialog: dialog.dismiss())
        with self._page.expect_event("dialog") as confirmation:
            self._delete.click()
        return confirmation.value

    def confirm_deletion(self, article_id: int) -> tuple[Dialog, Response]:
        endpoint = urljoin(self._page.url, f"/api/articles/{article_id}")
        self._page.once("dialog", lambda dialog: dialog.accept())
        with self._page.expect_response(
            lambda response: response.request.method == "DELETE" and response.url == endpoint
        ) as deletion, self._page.expect_event("dialog") as confirmation:
            self._delete.click()
        return confirmation.value, deletion.value

    def download_json(self) -> Download:
        with self._page.expect_download() as export:
            self._page.get_by_role("button", name="JSON", exact=True).click()
        return export.value
