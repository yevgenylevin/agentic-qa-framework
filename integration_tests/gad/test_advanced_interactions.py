import json
import re
import secrets
from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from playwright.sync_api import Error, Page, expect

from exercises.file_handling.secret_value import SecretValue


@pytest.fixture
def signed_in_user_id(guest_page: Page, gad_dataset, register_user) -> Iterator[int]:
    email = f"qa-interactions-{uuid4().hex}@example.invalid"
    password = SecretValue(secrets.token_urlsafe(24))
    gad_dataset.begin_mutation()
    try:
        registration = register_user(email, password, "Interactions")
        assert registration.status == 201
        # GAD can echo the password. Keep only the ID.
        user_id = registration.json()["id"]
        assert type(user_id) is int

        # Use GAD's login handler to populate the browser context's cookie jar.
        try:
            login = guest_page.request.post(
                "/process_login",
                form={"username": email, "password": password.reveal()},
                max_redirects=0,
            )
        except Error:
            raise AssertionError("Synthetic login request failed") from None
        assert login.status == 302
        assert login.headers.get("location") == "/welcome"
        guest_page.goto("/welcome", wait_until="domcontentloaded")
        expect(guest_page.get_by_test_id("hello")).to_have_text(f"Hi {email}!")
        yield user_id
    finally:
        gad_dataset.restore()


def test_account_deletion_preserves_account_on_dismissal_and_removes_it_on_acceptance(
    guest_page: Page, gad_environment, signed_in_user_id: int,
):
    guest_page.goto(f"/user.html?id={signed_in_user_id}", wait_until="domcontentloaded")
    expect(guest_page.get_by_test_id("id")).to_have_text(str(signed_in_user_id))
    # The profile's delete icon has no accessible name or test ID.
    delete_account = guest_page.locator(f'.delete[id="{signed_in_user_id}"]')
    expect(delete_account).to_be_visible()
    user_path = f"/api/users/{signed_in_user_id}"

    with gad_environment.client() as api:
        with api.get(user_path) as response:
            assert response.status_code == 200
            assert response.json()["id"] == signed_in_user_id
        before_dismissal = gad_environment.database_fingerprint(timeout=5)
        profile_url = guest_page.url

        guest_page.once("dialog", lambda dialog: dialog.dismiss())
        with guest_page.expect_event("dialog", timeout=5000) as dismissed:
            delete_account.click()

        confirmation = ("confirm", f"Are you sure that you want to delete item #{signed_in_user_id}?")
        assert (dismissed.value.type, dismissed.value.message) == confirmation
        expect(guest_page).to_have_url(profile_url)
        expect(delete_account).to_be_visible()
        with api.get(user_path) as response:
            assert response.status_code == 200
            assert response.json()["id"] == signed_in_user_id
        assert gad_environment.database_fingerprint(timeout=5) == before_dismissal

        guest_page.once("dialog", lambda dialog: dialog.accept())
        with guest_page.expect_response(
            lambda response: response.request.method == "DELETE"
            and response.url == f"{gad_environment.base_url}{user_path}"
        ) as deletion, guest_page.expect_event("dialog", timeout=5000) as accepted:
            delete_account.click()

        assert (accepted.value.type, accepted.value.message) == confirmation
        assert deletion.value.ok
        expect(guest_page.get_by_role("heading", name="Login", exact=True)).to_be_visible()
        with api.get(user_path) as response:
            assert response.status_code == 404


def test_article_import_rejects_non_json_and_publishes_and_exports_dropped_json(
    guest_page: Page, gad_environment, signed_in_user_id: int, tmp_path: Path,
):
    title = f"Synthetic article {uuid4().hex}"
    body = "Article prepared for the disposable GAD import workflow."
    guest_page.goto("/articlesupload.html", wait_until="domcontentloaded")
    upload = guest_page.get_by_role("button", name="Upload", exact=True)
    expect(upload).to_be_disabled()
    before_rejection = gad_environment.database_fingerprint(timeout=5)

    with guest_page.expect_file_chooser() as chooser:
        guest_page.get_by_text("browse", exact=True).click()
    chooser.value.set_files({"name": "article.txt", "mimeType": "text/plain", "buffer": title.encode()})

    expect(guest_page.get_by_text("Invalid file type! Must be application/json")).to_be_visible()
    expect(upload).to_be_disabled()
    assert gad_environment.database_fingerprint(timeout=5) == before_rejection
    with gad_environment.client() as api, api.get("/api/articles", params={"title": title}) as response:
        assert response.status_code == 200
        assert response.json() == []

    guest_page.locator("#dropzone").drop({"files": {
        "name": "article.json",
        "mimeType": "application/json",
        "buffer": json.dumps({"title": title, "body": body}).encode(),
    }})
    expect(guest_page.get_by_text('File "article.json" ready', exact=True)).to_be_visible()
    expect(upload).to_be_enabled()
    upload.click()
    notice = guest_page.locator("#infoContainer")
    expect(notice).to_contain_text("Article created!")
    notice.get_by_role("link", name="here", exact=True).click()
    expect(guest_page.get_by_test_id("article-title")).to_have_text(title)
    expect(guest_page.get_by_test_id("article-body")).to_have_text(body)

    with gad_environment.client() as api, api.get("/api/articles", params={"title": title}) as response:
        assert response.status_code == 200
        (article,) = response.json()
    assert article["title"] == title
    assert article["body"] == body
    assert article["user_id"] == signed_in_user_id
    expect(guest_page).to_have_url(re.compile(rf"/article\.html\?id={article['id']}$"))

    with guest_page.expect_download() as export:
        guest_page.get_by_role("button", name="JSON", exact=True).click()
    download = export.value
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
