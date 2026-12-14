import json
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import Page, expect

from exercises.gad.pages.article_detail import ArticleDetailPage
from exercises.gad.pages.article_import import ArticleImportPage


def test_account_deletion_preserves_account_on_dismissal_and_removes_it_on_acceptance(
    authenticated_gad, gad_environment,
):
    page = authenticated_gad.page
    signed_in_user_id = authenticated_gad.user_id
    page.goto(f"/user.html?id={signed_in_user_id}", wait_until="domcontentloaded")
    expect(page.get_by_test_id("id")).to_have_text(str(signed_in_user_id))
    # The profile's delete icon has no accessible name or test ID.
    delete_account = page.locator(f'.delete[id="{signed_in_user_id}"]')
    expect(delete_account).to_be_visible()
    user_path = f"/api/users/{signed_in_user_id}"

    with gad_environment.client() as api:
        with api.get(user_path) as response:
            assert response.status_code == 200
            assert response.json()["id"] == signed_in_user_id
        before_dismissal = gad_environment.database_fingerprint(timeout=5)
        profile_url = page.url

        page.once("dialog", lambda dialog: dialog.dismiss())
        with page.expect_event("dialog", timeout=5000) as dismissed:
            delete_account.click()

        confirmation = ("confirm", f"Are you sure that you want to delete item #{signed_in_user_id}?")
        assert (dismissed.value.type, dismissed.value.message) == confirmation
        expect(page).to_have_url(profile_url)
        expect(delete_account).to_be_visible()
        with api.get(user_path) as response:
            assert response.status_code == 200
            assert response.json()["id"] == signed_in_user_id
        assert gad_environment.database_fingerprint(timeout=5) == before_dismissal

        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(
            lambda response: response.request.method == "DELETE"
            and response.url == f"{gad_environment.base_url}{user_path}"
        ) as deletion, page.expect_event("dialog", timeout=5000) as accepted:
            delete_account.click()

        assert (accepted.value.type, accepted.value.message) == confirmation
        assert deletion.value.ok
        expect(page.get_by_role("heading", name="Login", exact=True)).to_be_visible()
        with api.get(user_path) as response:
            assert response.status_code == 404


def test_article_import_rejects_non_json_and_publishes_and_exports_dropped_json(
    authenticated_gad, gad_environment, tmp_path: Path,
):
    page = authenticated_gad.page
    title = f"Synthetic article {uuid4().hex}"
    body = "Article prepared for the disposable GAD import workflow."
    importer = ArticleImportPage(page)
    importer.goto()
    upload = importer.upload_button
    expect(upload).to_be_disabled()
    before_rejection = gad_environment.database_fingerprint(timeout=5)

    importer.choose_file({"name": "article.txt", "mimeType": "text/plain", "buffer": title.encode()})

    expect(importer.invalid_file_type).to_be_visible()
    expect(upload).to_be_disabled()
    assert gad_environment.database_fingerprint(timeout=5) == before_rejection
    with gad_environment.client() as api, api.get("/api/articles", params={"title": title}) as response:
        assert response.status_code == 200
        assert response.json() == []

    filename = "article.json"
    importer.drop_file({
        "name": filename,
        "mimeType": "application/json",
        "buffer": json.dumps({"title": title, "body": body}).encode(),
    })
    expect(importer.file_ready(filename)).to_be_visible()
    expect(upload).to_be_enabled()
    upload.click()
    expect(importer.notice).to_contain_text("Article created!")
    importer.created_article_link.click()
    detail = ArticleDetailPage(page)
    expect(detail.title).to_have_text(title)
    expect(detail.body).to_have_text(body)

    with gad_environment.client() as api, api.get("/api/articles", params={"title": title}) as response:
        assert response.status_code == 200
        (article,) = response.json()
    assert article["title"] == title
    assert article["body"] == body
    assert article["user_id"] == authenticated_gad.user_id
    expect(page).to_have_url(detail.url_pattern(article["id"]))

    download = detail.download_json()
    assert download.suggested_filename == "article_data.json"
    assert download.failure() is None
    destination = tmp_path / "article_data.json"
    download.save_as(destination)
    assert json.loads(destination.read_text(encoding="utf-8")) == article


def test_swagger_opens_in_a_new_tab_and_displays_the_local_article_response(
    guest_page: Page, gad_environment,
):
    tools_url = f"{gad_environment.base_url}/tools/index.html"
    guest_page.goto(tools_url, wait_until="domcontentloaded")
    swagger_link = guest_page.get_by_role("link", name="Swagger UI", exact=True)
    with guest_page.expect_popup() as tab:
        swagger_link.click()
    swagger = tab.value
    expect(swagger).to_have_url(f"{gad_environment.base_url}/tools/swagger.html")

    frame = swagger.frame_locator('iframe[src="../swagger/index.html"]')
    operation = frame.locator(".opblock-get").filter(has=frame.get_by_text("/articles/{id}", exact=True))
    operation.get_by_role("button").filter(has_text="GET").click()
    operation.get_by_role("button", name="Try it out", exact=True).click()
    operation.get_by_placeholder("id", exact=True).fill("1")

    article_url = f"{gad_environment.base_url}/api/articles/1"
    with swagger.expect_response(
        lambda response: response.request.method == "GET" and response.url == article_url
    ) as lookup:
        operation.get_by_role("button", name="Execute", exact=True).click()

    assert lookup.value.status == 200
    title = "How to write effective test cases"
    live_response = operation.locator(".live-responses-table")
    expect(live_response.get_by_role("cell", name="200", exact=True)).to_be_visible()
    expect(live_response).to_contain_text(f'"title": "{title}"')
    expect(live_response).to_contain_text('"id": 1')
    expect(guest_page).to_have_url(tools_url)
    expect(swagger_link).to_be_visible()
