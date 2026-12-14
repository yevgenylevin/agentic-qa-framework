from playwright.sync_api import FilePayload, Locator, Page


class ArticleImportPage:
    """Select or drop a caller-supplied file on the GAD article import page."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self.upload_button = page.get_by_role("button", name="Upload", exact=True)
        self.notice = page.locator("#infoContainer")
        self.invalid_file_type = page.get_by_text("Invalid file type! Must be application/json")
        self.created_article_link = self.notice.get_by_role("link", name="here", exact=True)

    def goto(self) -> None:
        self._page.goto("/articlesupload.html", wait_until="domcontentloaded")

    def choose_file(self, file: FilePayload) -> None:
        with self._page.expect_file_chooser() as chooser:
            self._page.get_by_text("browse", exact=True).click()
        chooser.value.set_files(file)

    def drop_file(self, file: FilePayload) -> None:
        self._page.locator("#dropzone").drop({"files": file})

    def file_ready(self, filename: str) -> Locator:
        return self._page.get_by_text(f'File "{filename}" ready', exact=True)
