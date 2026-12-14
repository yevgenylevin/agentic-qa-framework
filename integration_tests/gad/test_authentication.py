import re

from playwright.sync_api import BrowserContext, Error, expect

from exercises.api_testing.authentication import BearerTokenAuthStrategy
from exercises.file_handling.secret_value import SecretValue


AUTH_COOKIE_NAMES = frozenset({"firstname", "username", "email", "token", "expires", "id", "avatar"})
LOGIN_URL = re.compile(r"/login/?$")


def _capture_authentication(context: BrowserContext, gad_browser_context):
    """Keep the raw snapshot inside a closure and return a redacted API strategy."""
    try:
        snapshot = context.storage_state()
    except Error:
        raise AssertionError("Could not capture GAD authentication state") from None
    token = next((cookie["value"] for cookie in snapshot["cookies"] if cookie["name"] == "token"), "")
    if not token:
        raise AssertionError("GAD login did not issue a token cookie")
    authorization = BearerTokenAuthStrategy(SecretValue(token))

    def restore_context():
        return gad_browser_context(snapshot)

    return restore_context, authorization


def test_storage_state_restores_gad_identity_and_logout_clears_cookies_without_revocation(
    authenticated_gad, gad_browser_context, gad_environment,
):
    restore_context, authorization = _capture_authentication(authenticated_gad.page.context, gad_browser_context)
    greeting = f"Hi {authenticated_gad.email.reveal()}!"

    with gad_browser_context() as anonymous:
        page = anonymous.new_page()
        page.goto("/welcome", wait_until="domcontentloaded")
        expect(page).to_have_url(LOGIN_URL)
        expect(page.get_by_role("heading", name="Login", exact=True)).to_be_visible()
    with gad_environment.client() as anonymous_api, anonymous_api.get("/api/login") as response:
        assert response.status_code == 401

    with gad_environment.client(authorization) as authenticated_api:
        with authenticated_api.get("/api/login") as response:
            assert response.status_code == 200

        with restore_context() as restored:
            page = restored.new_page()
            page.goto("/welcome", wait_until="domcontentloaded")
            expect(page.get_by_test_id("hello")).to_have_text(greeting)

            page.goto("/logout", wait_until="domcontentloaded")
            expect(page).to_have_url(LOGIN_URL)
            has_auth_cookies = any(cookie["name"] in AUTH_COOKIE_NAMES for cookie in restored.cookies())
            assert not has_auth_cookies, "Logout should clear the GAD authentication cookies"

            page.goto("/welcome", wait_until="domcontentloaded")
            expect(page).to_have_url(LOGIN_URL)
            expect(page.get_by_role("heading", name="Login", exact=True)).to_be_visible()

        # Characterize the pinned GAD behavior with an independent API client.
        with authenticated_api.get("/api/login") as response:
            assert response.status_code == 200, "The pre-logout bearer remains valid in GAD v2.9.0"

        with restore_context() as replayed:
            page = replayed.new_page()
            page.goto("/welcome", wait_until="domcontentloaded")
            expect(page.get_by_test_id("hello")).to_have_text(greeting)
