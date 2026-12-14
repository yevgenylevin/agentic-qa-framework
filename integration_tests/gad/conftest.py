from collections.abc import Callable, Iterator
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Browser, Error, Page, Response, Route, expect

from exercises.file_handling.secret_value import SecretValue
from exercises.gad.accounts import SyntheticAccount, provision_account
from exercises.gad.dataset import DefaultDataset
from exercises.gad.environment import DisposableGad


@pytest.fixture(scope="session")
def gad_environment(request: pytest.FixtureRequest) -> Iterator[DisposableGad]:
    if hasattr(request.config, "workerinput"):
        pytest.fail("Run the GAD smoke suite sequentially", pytrace=False)
    with DisposableGad() as environment:
        yield environment


@pytest.fixture(scope="session")
def gad_dataset(gad_environment: DisposableGad) -> DefaultDataset:
    dataset = DefaultDataset(gad_environment)
    dataset.verify()
    return dataset


@pytest.fixture(autouse=True)
def require_clean_dataset(gad_dataset: DefaultDataset) -> None:
    gad_dataset.require_ready()


@pytest.fixture
def synthetic_account(gad_dataset: DefaultDataset) -> Iterator[SyntheticAccount]:
    with provision_account(gad_dataset) as account:
        yield account


@pytest.fixture
def guest_page(browser: Browser, gad_environment: DisposableGad) -> Iterator[Page]:
    origin = urlsplit(gad_environment.base_url).netloc
    with browser.new_context(base_url=gad_environment.base_url, service_workers="block") as context:
        def local_requests_only(route: Route) -> None:
            url = urlsplit(route.request.url)
            if url.scheme == "http" and url.netloc == origin:
                route.continue_()
            else:
                route.abort()

        context.route("**/*", local_requests_only)
        context.route_web_socket("**/*", lambda socket: socket.close())
        yield context.new_page()


@pytest.fixture
def register_user(
    guest_page: Page, gad_environment: DisposableGad,
) -> Callable[[str, SecretValue, str], Response]:
    def submit(email: str, password: SecretValue, surname: str) -> Response:
        guest_page.goto("/register.html", wait_until="domcontentloaded")
        endpoint = f"{gad_environment.base_url}/api/users"
        guest_page.get_by_test_id("firstname-input").fill("Synthetic")
        guest_page.get_by_test_id("lastname-input").fill(surname)
        guest_page.get_by_test_id("email-input").fill(email)
        try:
            guest_page.get_by_test_id("password-input").fill(password.reveal())
        except Error:
            raise AssertionError("Could not fill the synthetic registration password") from None
        # The form selects a default avatar after its options finish loading.
        expect(guest_page.locator("form").get_by_role("combobox")).not_to_have_value("")

        def is_registration(response: Response) -> bool:
            request = response.request
            if request.method != "POST" or request.url != endpoint:
                return False
            submission = request.post_data_json
            return (
                isinstance(submission, dict)
                and submission.get("email") == email
                and submission.get("lastname") == surname
            )

        with guest_page.expect_response(is_registration) as registration:
            guest_page.get_by_test_id("register-button").click()
        return registration.value

    return submit
