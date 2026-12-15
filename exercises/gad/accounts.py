"""Provision and verify a synthetic GAD reader in a disposable dataset."""

import secrets
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from uuid import uuid4

from requests.exceptions import RequestException

from exercises.api_testing.authentication import BearerTokenAuthStrategy
from exercises.api_testing.http_client import HttpClient
from exercises.api_testing.http_exceptions import HttpTransportError
from exercises.file_handling.secret_value import SecretValue
from exercises.gad.dataset import DefaultDataset
from exercises.gad.environment import GadError, wait_until


@dataclass(frozen=True)
class SyntheticAccount:
    user_id: int
    shop_account_id: int
    role_id: int
    client: HttpClient = field(repr=False, compare=False)


def _request(
    client: HttpClient, method: str, path: str, expected: int,
    body: Callable[[], dict] | None = None,
) -> dict:
    # Successful registration can echo the password. Keep response bodies and
    # transport exceptions out of provisioning diagnostics.
    try:
        with client.request(method, path, json=body() if body else None) as response:
            if response.status_code != expected:
                raise GadError(f"GAD {method} {path} returned HTTP {response.status_code}, expected {expected}")
            result = response.json()
    except (HttpTransportError, RequestException, ValueError):
        raise GadError(f"GAD {method} {path} did not return a usable response") from None
    if not isinstance(result, dict):
        del result
        raise GadError(f"GAD {method} {path} returned an unexpected response shape")
    return result


def _register(client: HttpClient, email: SecretValue, password: SecretValue) -> int:
    user_id = _request(client, "POST", "/api/users", 201, lambda: {
        "firstname": "Synthetic",
        "lastname": "GadSmoke",
        "avatar": "./data/users/qa-probe.png",
        "email": email.reveal(),
        "password": password.reveal(),
    }).get("id")
    if type(user_id) is not int:
        raise GadError("GAD registration did not return a numeric user ID")
    return user_id


def authenticate_api(client: HttpClient, email: SecretValue, password: SecretValue) -> BearerTokenAuthStrategy:
    """Exchange synthetic credentials for an in-memory bearer authentication strategy."""
    try:
        return BearerTokenAuthStrategy(SecretValue(
            _request(client, "POST", "/api/login", 200, lambda: {
                "email": email.reveal(), "password": password.reveal(),
            }).get("access_token")
        ))
    except (TypeError, ValueError):
        raise GadError("GAD login did not return a usable bearer token") from None


def _wait_for_shop_account(client: HttpClient, user_id: int, shop_id: int) -> None:
    def account_is_visible(remaining: float) -> bool:
        timeout = min(2.0, remaining / 2)
        try:
            with client.get("/api/book-shop-accounts", timeout=(timeout, timeout)) as response:
                if response.status_code == 404:
                    return False
                if response.status_code != 200:
                    raise GadError(f"Book Shop account lookup returned HTTP {response.status_code}")
                account = response.json()
        except (HttpTransportError, RequestException, ValueError):
            raise GadError("Book Shop account lookup did not return a usable response") from None
        if not isinstance(account, dict) or account.get("id") != shop_id or account.get("user_id") != user_id:
            raise GadError("Book Shop account lookup did not identify the provisioned reader")
        return True

    wait_until(account_is_visible, 10, "Provisioned Book Shop account did not become readable")


@contextmanager
def provision_account(dataset: DefaultDataset) -> Iterator[SyntheticAccount]:
    """Own a synthetic account until the verified default seed is restored."""
    environment = dataset.environment
    with dataset.mutation():
        email = SecretValue(f"qa-gad-{uuid4().hex}@example.invalid")
        password = SecretValue(secrets.token_urlsafe(24))
        with dataset.owned_resource(environment.client()) as public:
            user_id = _register(public, email, password)
            authorization = authenticate_api(public, email, password)
        with dataset.owned_resource(environment.client(authorization)) as authenticated:
            _request(authenticated, "GET", "/api/login", 200)
            environment.verify_ownership()
            shop_id = _request(authenticated, "POST", "/api/book-shop-accounts", 201, dict).get("id")
            if type(shop_id) is not int:
                raise GadError("GAD Book Shop provisioning did not return a numeric account ID")
            _wait_for_shop_account(authenticated, user_id, shop_id)
            account = _request(authenticated, "POST", "/api/book-shop-authorize", 200, dict)
            if (account.get("id") != shop_id
                    or account.get("user_id") != user_id or account.get("role_id") != 2):
                raise GadError("GAD did not authorize the provisioned Book Shop reader")
            yield SyntheticAccount(user_id, shop_id, 2, authenticated)
