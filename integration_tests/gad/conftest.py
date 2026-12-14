import secrets
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from playwright.sync_api import Browser, BrowserContext, Error, Page, Response, Route, StorageState, expect

from exercises.file_handling.secret_value import SecretValue
from exercises.gad.accounts import SyntheticAccount, provision_account
from exercises.gad.dataset import DefaultDataset
from exercises.gad.environment import DisposableGad
from exercises.gad.pages.registration import RegistrationPage


@dataclass(frozen=True)
class AuthenticatedGad:
    page: Page
    user_id: int
    email: SecretValue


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
def gad_browser_context(browser: Browser, gad_environment: DisposableGad):
    origin = urlsplit(gad_environment.base_url).netloc

    def local_requests_only(route: Route) -> None:
        url = urlsplit(route.request.url)
        if url.scheme == "http" and url.netloc == origin:
            route.continue_()
        else:
            route.abort()

    @contextmanager
    def open_context(storage_state: StorageState | None = None) -> Iterator[BrowserContext]:
        try:
            context = browser.new_context(
                base_url=gad_environment.base_url,
                service_workers="block",
                storage_state=storage_state,
            )
        except Error:
            raise AssertionError("Could not create a disposable GAD browser context") from None
        with context:
            context.route("**/*", local_requests_only)
            context.route_web_socket("**/*", lambda socket: socket.close())
            yield context

    return open_context


@pytest.fixture
def guest_page(gad_browser_context) -> Iterator[Page]:
    with gad_browser_context() as context:
        yield context.new_page()


@pytest.fixture
def register_user(
    guest_page: Page, gad_environment: DisposableGad,
) -> Callable[[str, SecretValue, str], Response]:
    registration = RegistrationPage(guest_page, gad_environment.base_url)

    def submit(email: str, password: SecretValue, surname: str) -> Response:
        return registration.register(first_name="Synthetic", last_name=surname, email=email, password=password)

    return submit


@pytest.fixture
def authenticated_gad(gad_browser_context, gad_dataset: DefaultDataset) -> Iterator[AuthenticatedGad]:
    """Own a synthetic account and its API-assisted browser login for one test."""
    email = SecretValue(f"qa-browser-{uuid4().hex}@example.invalid")
    password = SecretValue(secrets.token_urlsafe(24))
    gad_dataset.begin_mutation()
    try:
        with gad_browser_context() as context:
            page = context.new_page()
            registration = RegistrationPage(page, gad_dataset.environment.base_url).register(
                first_name="Synthetic", last_name="Interactions", email=email.reveal(), password=password,
            )
            assert registration.status == 201
            # The response can echo the password. Inspect only the ID.
            user_id = registration.json()["id"]
            assert type(user_id) is int

            # GAD's login CSP causes WebKit to upgrade the form POST to HTTPS.
            # Use the same server login handler without changing the HTTP guard.
            try:
                login = page.request.post(
                    "/process_login",
                    form={"username": email.reveal(), "password": password.reveal()},
                    max_redirects=0,
                )
            except Error:
                raise AssertionError("Synthetic login request failed") from None
            status = login.status
            redirected_to_welcome = login.headers.get("location") == "/welcome"
            login.dispose()
            assert status == 302
            assert redirected_to_welcome, "Synthetic login did not redirect to /welcome"
            page.goto("/welcome", wait_until="domcontentloaded")
            expect(page.get_by_test_id("hello")).to_have_text(f"Hi {email.reveal()}!")
            yield AuthenticatedGad(page, user_id, email)
    finally:
        gad_dataset.restore()
