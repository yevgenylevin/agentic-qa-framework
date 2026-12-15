import secrets
from uuid import uuid4

from playwright.sync_api import expect

from exercises.api_testing.http_client import HttpClient
from exercises.file_handling.secret_value import SecretValue
from exercises.gad.pages.registration import RegistrationPage


def _registered_user_ids(client: HttpClient, email: str) -> list[int]:
    with client.get("/api/users", params={"email": email}) as response:
        assert response.status_code == 200
        return [user["id"] for user in response.json()]


def test_registration_creates_one_account_and_rejects_duplicate_without_changes(gad_browser_context, gad_dataset):
    email = f"qa-registration-{uuid4().hex}@example.invalid"
    password = SecretValue(secrets.token_urlsafe(24))
    environment = gad_dataset.environment
    with gad_dataset.mutation(), gad_browser_context() as context:
        guest_page = context.new_page()
        registration_page = RegistrationPage(guest_page, environment.base_url)
        with gad_dataset.owned_resource(environment.client()) as api:
            before_creation = environment.database_fingerprint(timeout=5)

            registration = registration_page.register(
                first_name="Synthetic", last_name="Original", email=email, password=password,
            )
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
            rejected = registration_page.register(
                first_name="Synthetic", last_name="Replacement", email=email, password=password,
            )
            assert rejected.status == 409
            assert rejected.json()["error"]["message"] == "Email not unique"
            expect(guest_page.get_by_text("User not created! Email not unique", exact=True)).to_be_visible()
            expect(guest_page.get_by_test_id("register-button")).to_be_enabled()

            assert _registered_user_ids(api, email) == [user_id]
            assert environment.database_fingerprint(timeout=5) == before_duplicate
