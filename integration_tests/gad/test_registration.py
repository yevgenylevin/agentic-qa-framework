import secrets
from urllib.parse import urlsplit
from uuid import uuid4

from playwright.sync_api import Error, Page, Response, expect

from exercises.api_testing.http_client import HttpClient
from exercises.file_handling.secret_value import SecretValue


def _submit_registration(page: Page, email: str, password: SecretValue, surname: str) -> Response:
    page.goto("/register.html", wait_until="domcontentloaded")
    origin = urlsplit(page.url).netloc
    page.get_by_test_id("firstname-input").fill("Synthetic")
    page.get_by_test_id("lastname-input").fill(surname)
    page.get_by_test_id("email-input").fill(email)
    try:
        page.get_by_test_id("password-input").fill(password.reveal())
    except Error:
        raise AssertionError("Could not fill the synthetic registration password") from None
    # The form selects a default avatar after its options finish loading.
    expect(page.locator("form").get_by_role("combobox")).not_to_have_value("")

    def is_registration(response: Response) -> bool:
        request = response.request
        url = urlsplit(request.url)
        if request.method != "POST" or (url.scheme, url.netloc, url.path) != ("http", origin, "/api/users"):
            return False
        submission = request.post_data_json
        return (
            isinstance(submission, dict)
            and submission.get("email") == email
            and submission.get("lastname") == surname
        )

    with page.expect_response(is_registration) as registration:
        page.get_by_test_id("register-button").click()
    return registration.value


def _registered_user_ids(client: HttpClient, email: str) -> list[int]:
    with client.get("/api/users", params={"email": email}) as response:
        assert response.status_code == 200
        return [user["id"] for user in response.json()]


def test_registration_creates_one_account_and_rejects_duplicate_without_changes(guest_page, gad_dataset):
    email = f"qa-registration-{uuid4().hex}@example.invalid"
    password = SecretValue(secrets.token_urlsafe(24))
    environment = gad_dataset.environment
    gad_dataset.begin_mutation()
    try:
        with environment.client() as api:
            before_creation = environment.database_fingerprint(timeout=5)

            registration = _submit_registration(guest_page, email, password, "Original")
            assert registration.status == 201
            # Read just the ID because GAD can echo the password in this response.
            user_id = registration.json()["id"]
            assert type(user_id) is int
            expect(guest_page.get_by_text("User created", exact=True)).to_be_visible()
            expect(guest_page.get_by_test_id("register-button")).to_be_disabled()

            assert _registered_user_ids(api, email) == [user_id]
            before_duplicate = environment.database_fingerprint(timeout=5)
            assert before_duplicate != before_creation

            # The click completes, but the attempted replacement name must not be persisted.
            rejected = _submit_registration(guest_page, email, password, "Replacement")
            assert rejected.status == 409
            assert rejected.json()["error"]["message"] == "Email not unique"
            expect(guest_page.get_by_text("User not created! Email not unique", exact=True)).to_be_visible()
            expect(guest_page.get_by_test_id("register-button")).to_be_enabled()

            assert _registered_user_ids(api, email) == [user_id]
            assert environment.database_fingerprint(timeout=5) == before_duplicate
    finally:
        gad_dataset.restore()
