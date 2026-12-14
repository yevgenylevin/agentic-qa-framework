import re

from playwright.sync_api import Download, Page


class ArticleDetailPage:
    """Expose article content and its JSON download on a caller-owned page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self.title = page.get_by_test_id("article-title")
        self.body = page.get_by_test_id("article-body")

    @staticmethod
    def url_pattern(article_id: int) -> re.Pattern[str]:
        return re.compile(rf"/article\.html\?id={article_id}$")

    def download_json(self) -> Download:
        with self._page.expect_download() as export:
            self._page.get_by_role("button", name="JSON", exact=True).click()
        return export.value
