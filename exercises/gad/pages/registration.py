from playwright.sync_api import Error, Page, Response, expect

from exercises.file_handling.secret_value import SecretValue


class RegistrationPage:
    """Submit the GAD registration form on a caller-owned page."""

    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._endpoint = f"{base_url}/api/users"

    def register(
        self, *, first_name: str, last_name: str, email: str, password: SecretValue,
    ) -> Response:
        self._page.goto("/register.html", wait_until="domcontentloaded")
        self._page.get_by_test_id("firstname-input").fill(first_name)
        self._page.get_by_test_id("lastname-input").fill(last_name)
        self._page.get_by_test_id("email-input").fill(email)
        # Wait for the default avatar before entering the password.
        expect(self._page.locator("form").get_by_role("combobox")).not_to_have_value("")

        def is_registration(response: Response) -> bool:
            request = response.request
            if request.method != "POST" or request.url != self._endpoint:
                return False
            submission = request.post_data_json
            return (
                isinstance(submission, dict)
                and submission.get("email") == email
                and submission.get("lastname") == last_name
            )

        try:
            self._page.get_by_test_id("password-input").fill(password.reveal())
        except Error:
            raise AssertionError("Could not fill the synthetic registration password") from None
        with self._page.expect_response(is_registration) as registration:
            self._page.get_by_test_id("register-button").click()
        return registration.value
