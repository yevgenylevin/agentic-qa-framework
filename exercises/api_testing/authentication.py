import re
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from requests.auth import AuthBase, HTTPBasicAuth
from requests.exceptions import InvalidHeader
from requests.models import PreparedRequest
from requests.utils import check_header_validity

from exercises.file_handling.credential_loader import (
    load_required_secret,
)
from exercises.file_handling.secret_value import SecretValue
from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
)
from exercises.file_handling.yaml_configuration_validator import (
    validate_api_authentication_configuration,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)


_HEADER_NAME_PATTERN = re.compile(
    r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+"
)
_AUTHENTICATION_CONFLICT_HEADERS = frozenset({
    "authorization",
    "proxy-authorization",
    "host",
    "forwarded",
    "x-forwarded-host",
    "x-forwarded-proto",
    "x-forwarded-port",
    "proxy-connection",
})
_RESERVED_API_KEY_HEADERS = _AUTHENTICATION_CONFLICT_HEADERS | frozenset({
    "content-length",
    "transfer-encoding",
    "connection",
    "keep-alive",
    "upgrade",
    "te",
    "trailer",
    "cookie",
})


_BEARER_TOKEN_PATTERN = re.compile(
    r"[A-Za-z0-9\-._~+/]+=*"
)


class AuthenticationStrategy(AuthBase, ABC):
    """Requests-compatible authentication strategy with redacted output."""

    @property
    @abstractmethod
    def header_names(self) -> frozenset[str]:
        """Return the lower-case header names written by this strategy."""

    @property
    def protected_header_names(self) -> frozenset[str]:
        """Return headers reserved for authentication or request routing."""

        return self.header_names | _AUTHENTICATION_CONFLICT_HEADERS | {"x-api-key"}

    @abstractmethod
    def __call__(
        self,
        request: PreparedRequest,
    ) -> PreparedRequest:
        """Apply this strategy to a prepared request."""

    def __str__(self) -> str:
        return f"{type(self).__name__}([REDACTED])"

    def __repr__(self) -> str:
        return f"{type(self).__name__}([REDACTED])"


class BasicAuthStrategy(AuthenticationStrategy):
    """Apply HTTP Basic authentication using requests' implementation."""

    def __init__(
        self,
        username: SecretValue,
        password: SecretValue,
    ) -> None:
        username_value = _reveal_secret(username, "username")
        password_value = _reveal_secret(password, "password")

        if ":" in username_value:
            raise ValueError(
                "Basic authentication credentials are malformed"
            )
        _validate_basic_credential(username_value)
        _validate_basic_credential(password_value)

        self._http_auth = HTTPBasicAuth(
            username_value,
            password_value,
        )

    @property
    def header_names(self) -> frozenset[str]:
        return frozenset({"authorization"})

    def __call__(
        self,
        request: PreparedRequest,
    ) -> PreparedRequest:
        return self._http_auth(request)


class ApiKeyAuthStrategy(AuthenticationStrategy):
    """Apply an API key to a configured request header."""

    DEFAULT_HEADER_NAME = "X-API-Key"

    def __init__(
        self,
        api_key: SecretValue,
        *,
        header_name: str = DEFAULT_HEADER_NAME,
    ) -> None:
        self._api_key = api_key
        value = _reveal_secret(api_key, "API key")
        _validate_auth_header(header_name, value)

        if header_name.lower() in _RESERVED_API_KEY_HEADERS:
            raise ValueError(
                "API key header name is reserved"
            )

        self._header_name = header_name

    @property
    def header_name(self) -> str:
        return self._header_name

    @property
    def header_names(self) -> frozenset[str]:
        return frozenset({self.header_name.lower()})

    def __call__(
        self,
        request: PreparedRequest,
    ) -> PreparedRequest:
        request.headers[self.header_name] = self._api_key.reveal()
        return request


class BearerTokenAuthStrategy(AuthenticationStrategy):
    """Apply a syntactically valid Bearer token in Authorization."""

    def __init__(self, token: SecretValue) -> None:
        self._token = token
        value = _reveal_secret(token, "Bearer token")
        if not _BEARER_TOKEN_PATTERN.fullmatch(value):
            raise ValueError(
                "Bearer authentication token is malformed"
            )
        _validate_auth_header("Authorization", value)

    @property
    def header_names(self) -> frozenset[str]:
        return frozenset({"authorization"})

    def __call__(
        self,
        request: PreparedRequest,
    ) -> PreparedRequest:
        request.headers["Authorization"] = (
            f"Bearer {self._token.reveal()}"
        )
        return request


def create_authentication_strategy(
    configuration: dict[str, Any] | None,
    *,
    env_path: Path = DEFAULT_ENV_PATH,
    process_environment: Mapping[str, str] | None = None,
) -> AuthenticationStrategy | None:
    """Build a strategy from credential-name-only configuration."""

    if configuration is None:
        return None

    validate_api_authentication_configuration(configuration)
    mode = configuration["mode"]

    if mode == "none":
        return None

    if mode == "basic":
        username_name = configuration["username_credential_name"]
        password_name = configuration["password_credential_name"]
        username = _load_credential(
            username_name,
            env_path,
            process_environment,
        )
        password = _load_credential(
            password_name,
            env_path,
            process_environment,
        )
        return _build_configured_strategy(
            "basic",
            lambda: BasicAuthStrategy(username, password),
        )

    if mode == "api_key":
        credential_name = configuration["credential_name"]
        header_name = configuration.get(
            "header_name",
            ApiKeyAuthStrategy.DEFAULT_HEADER_NAME,
        )
        secret = _load_credential(
            credential_name,
            env_path,
            process_environment,
        )
        return _build_configured_strategy(
            "api_key",
            lambda: ApiKeyAuthStrategy(
                secret,
                header_name=header_name,
            ),
        )

    credential_name = configuration["credential_name"]
    secret = _load_credential(
        credential_name,
        env_path,
        process_environment,
    )
    return _build_configured_strategy(
        "bearer",
        lambda: BearerTokenAuthStrategy(secret),
    )


def _reveal_secret(
    secret: SecretValue,
    name: str,
) -> str:
    if not isinstance(secret, SecretValue):
        raise TypeError(
            f"{name} must be provided as a SecretValue"
        )

    value = secret.reveal()
    if not value or not value.strip():
        raise ValueError(
            f"{name} must not be blank"
        )
    return value


def _validate_basic_credential(value: str) -> None:
    if any(
        ord(character) < 32 or ord(character) == 127
        for character in value
    ):
        raise ValueError(
            "Basic authentication credentials are malformed"
        )
    try:
        value.encode("latin-1")
    except UnicodeEncodeError:
        raise ValueError(
            "Basic authentication credentials are malformed"
        ) from None


def _validate_auth_header(
    name: str,
    value: str,
) -> None:
    if (
        not isinstance(name, str)
        or not _HEADER_NAME_PATTERN.fullmatch(name)
    ):
        raise ValueError(
            "Authentication header name is malformed"
        )
    if any(
        ord(character) < 32 or ord(character) == 127
        for character in value
    ):
        raise ValueError(
            "Authentication header value is malformed"
        )
    try:
        check_header_validity((name, value))
        value.encode("latin-1")
    except (InvalidHeader, UnicodeEncodeError):
        raise ValueError(
            "Authentication header value is malformed"
        ) from None


def _load_credential(
    name: str,
    env_path: Path,
    process_environment: Mapping[str, str] | None,
) -> SecretValue:
    return load_required_secret(
        name,
        env_path=env_path,
        process_environment=process_environment,
    )


def _build_configured_strategy(
    mode: str,
    factory: Callable[[], AuthenticationStrategy],
) -> AuthenticationStrategy:
    try:
        return factory()
    except (TypeError, ValueError):
        raise ConfigurationError(
            f"api.authentication {mode} values are malformed"
        ) from None
