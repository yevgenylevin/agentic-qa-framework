import math
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from types import TracebackType
from typing import Any, Self
from urllib.parse import unquote, urlsplit

import requests
from requests.exceptions import InvalidHeader
from requests.utils import check_header_validity

from exercises.api_testing.authentication import (
    AuthenticationStrategy,
    create_authentication_strategy,
)
from exercises.file_handling.yaml_configuration_validator import (
    require_fields,
    require_integer,
    require_type,
    validate_api_authentication_configuration,
    validate_authenticated_api_transport,
    validate_configured_api_transport,
)
from exercises.file_handling.unified_configuration_loader import (
    DEFAULT_ENV_PATH,
)
from exercises.file_handling.yaml_strict_parser import (
    ConfigurationError,
)
from exercises.api_testing.http_exceptions import (
    HttpTimeoutError,
    HttpConnectionError,
    HttpConnectTimeoutError,
    HttpReadTimeoutError,
    HttpSSLError,
    HttpTransportError,
)

_HEADER_NAME_PATTERN = re.compile(
    r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+"
)
_SUPPORTED_HTTP_METHODS = frozenset(
    {"GET", "POST", "PUT", "PATCH", "DELETE"}
)
_TRANSPORT_ERRORS: tuple[
    tuple[type[requests.exceptions.RequestException], type[HttpTransportError], str], ...
] = (
    (
        requests.exceptions.ConnectTimeout,
        HttpConnectTimeoutError,
        "HTTP connection timed out",
    ),
    (requests.exceptions.ReadTimeout, HttpReadTimeoutError, "HTTP read timed out"),
    (requests.exceptions.SSLError, HttpSSLError, "HTTP SSL/TLS failure"),
    (
        requests.exceptions.ConnectionError,
        HttpConnectionError,
        "HTTP connection failed",
    ),
    (requests.exceptions.Timeout, HttpTimeoutError, "HTTP request timed out"),
)

type TimeoutValue = int | float | tuple[
    int | float,
    int | float,
]


class HttpClient:
    """HTTP client that owns and closes its requests session.

    An injected session factory must return a fresh compatible session for
    each client.
    """

    def __init__(
        self,
        base_url: str,
        timeout: TimeoutValue = 5.0,
        *,
        verify_ssl: bool = True,
        default_headers: dict[str, str] | None = None,
        session_factory: Callable[[], requests.Session] | None = None,
        authentication_strategy: AuthenticationStrategy | None = None,
        allow_insecure_loopback: bool = False,
    ) -> None:

        if not isinstance(base_url, str):
            raise TypeError("base_url must be a string")

        self._base_url = self._normalize_base_url(base_url)

        self._validate_timeout(timeout)

        if type(verify_ssl) is not bool:
            raise TypeError("verify_ssl must be a Boolean")
        if type(allow_insecure_loopback) is not bool:
            raise TypeError("allow_insecure_loopback must be a Boolean")

        self._validate_headers(default_headers)

        if (
            authentication_strategy is not None
            and not isinstance(
                authentication_strategy,
                AuthenticationStrategy,
            )
        ):
            raise TypeError(
                "authentication_strategy must implement "
                "AuthenticationStrategy"
            )

        self._validate_authentication_header_collisions(
            authentication_strategy,
            default_headers,
        )
        if authentication_strategy is not None:
            validate_authenticated_api_transport(
                self._base_url, verify_ssl, allow_insecure_loopback
            )

        if (
            session_factory is not None
            and not callable(session_factory)
        ):
            raise TypeError("session_factory must be callable")

        self._timeout = timeout
        factory = (
            requests.Session
            if session_factory is None
            else session_factory
        )
        session = factory()
        if authentication_strategy is not None:
            try:
                self._secure_authenticated_session(session, authentication_strategy)
            except (TypeError, ValueError):
                session.close()
                raise

        self._session = session
        self._session.verify = verify_ssl

        if default_headers is not None:
            self._session.headers.update(default_headers)

        self._authentication_strategy = authentication_strategy
        self._closed = False

    @staticmethod
    def _validate_scalar_timeout(
        timeout: int | float,
    ) -> None:

        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
        ):
            raise TypeError(
                "timeout must be an integer or float"
            )

        if timeout <= 0 or (
            isinstance(timeout, float)
            and not math.isfinite(timeout)
        ):
            raise ValueError(
                "timeout must be a positive finite number"
            )

    @staticmethod
    def _validate_timeout(timeout: TimeoutValue) -> None:

        if isinstance(timeout, tuple):
            if len(timeout) != 2:
                raise ValueError(
                    "timeout tuple must contain exactly two values"
                )

            for value in timeout:
                HttpClient._validate_scalar_timeout(value)

            return

        HttpClient._validate_scalar_timeout(timeout)

    @classmethod
    def from_configuration(
        cls,
        configuration: dict[str, Any],
        *,
        session_factory: Callable[[], requests.Session] | None = None,
        env_path: Path = DEFAULT_ENV_PATH,
        process_environment: Mapping[str, str] | None = None,
    ) -> Self:

        require_type(
            configuration,
            dict,
            "configuration",
        )

        if "api" not in configuration:
            raise ConfigurationError(
                "configuration is missing the api section"
            )

        api_configuration = configuration["api"]

        require_fields(
            api_configuration,
            {"base_url", "timeout", "verify_ssl"},
            "api",
            optional_fields={"authentication", "allow_insecure_loopback"},
        )
        require_type(
            api_configuration["base_url"],
            str,
            "api.base_url",
        )
        require_integer(
            api_configuration["timeout"],
            1,
            "api.timeout",
        )
        require_type(
            api_configuration["verify_ssl"],
            bool,
            "api.verify_ssl",
        )

        authentication_configuration = api_configuration.get("authentication")
        if "authentication" in api_configuration:
            if not isinstance(authentication_configuration, dict):
                raise ConfigurationError("api.authentication must be a mapping")
            validate_api_authentication_configuration(authentication_configuration)
        validate_configured_api_transport(api_configuration)

        authentication_strategy = create_authentication_strategy(
            authentication_configuration,
            env_path=env_path,
            process_environment=process_environment,
        )

        return cls(
            api_configuration["base_url"],
            timeout=api_configuration["timeout"],
            verify_ssl=api_configuration["verify_ssl"],
            session_factory=session_factory,
            authentication_strategy=authentication_strategy,
            allow_insecure_loopback=api_configuration.get("allow_insecure_loopback", False),
        )

    @staticmethod
    def _secure_authenticated_session(
        session: requests.Session,
        strategy: AuthenticationStrategy,
    ) -> None:
        if session.proxies:
            raise ValueError("Strategy authentication does not allow session proxies")
        HttpClient._validate_authentication_header_collisions(strategy, session.headers)
        session.trust_env = False

    @staticmethod
    def _validate_authentication_header_collisions(
        authentication_strategy: AuthenticationStrategy | None,
        headers: Mapping[str, str] | None,
    ) -> None:
        if authentication_strategy is None or headers is None:
            return

        if not isinstance(headers, Mapping):
            raise TypeError(
                "HTTP session headers must be a mapping"
            )

        protected_names = (
            authentication_strategy.protected_header_names
        )
        for name in headers:
            if (
                isinstance(name, str)
                and name.lower() in protected_names
            ):
                raise ValueError(
                    "HTTP header conflicts with configured authentication"
                )

    @staticmethod
    def _validate_headers(
        headers: dict[str, str] | None,
    ) -> None:

        if headers is None:
            return

        if not isinstance(headers, dict):
            raise TypeError("headers must be a dictionary")

        for name, value in headers.items():
            if not isinstance(name, str):
                raise TypeError(
                    "header names must be strings"
                )

            if not isinstance(value, str):
                raise TypeError(
                    "header values must be strings"
                )

        for name in headers:
            if not _HEADER_NAME_PATTERN.fullmatch(name):
                raise ValueError(
                    f"Invalid HTTP header name: {name!r}"
                )

        seen_names = set()

        for name in headers:
            normalized_name = name.lower()

            if normalized_name in seen_names:
                raise ValueError(
                    "Duplicate HTTP header names are not allowed"
                )

            seen_names.add(normalized_name)

        for name, value in headers.items():
            if any(
                (
                    ord(character) < 32
                    and character != "\t"
                )
                or ord(character) == 127
                for character in value
            ):
                raise ValueError(
                    f"HTTP header value for {name!r} "
                    "contains a prohibited control character"
                )

        for name, value in headers.items():
            try:
                check_header_validity((name, value))
            except InvalidHeader:
                raise ValueError(
                    "Invalid HTTP header syntax"
                ) from None

        for name, value in headers.items():
            try:
                value.encode("latin-1")
            except UnicodeEncodeError:
                raise ValueError(
                    f"HTTP header value for {name!r} "
                    "is not Latin-1 encodable"
                ) from None

    @staticmethod
    def _normalize_base_url(base_url: str) -> str:

        if not base_url or any(
            character.isspace() for character in base_url
        ):
            raise ValueError(
                "Base URL must not be empty or contain whitespace"
            )

        parsed = urlsplit(base_url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError(
                "Base URL must use HTTP or HTTPS"
            )

        if not parsed.hostname:
            raise ValueError(
                "Base URL must contain a hostname"
            )

        if (
            parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError(
                "Base URL must not contain credentials"
            )

        if "?" in base_url or "#" in base_url:
            raise ValueError(
                "Base URL must not contain a query or fragment"
            )

        try:
            port = parsed.port
        except ValueError as exc:
            raise ValueError(
                "Base URL contains an invalid port"
            ) from exc

        if port == 0:
            raise ValueError(
                "Base URL contains an invalid port"
            )

        return base_url.rstrip("/")

    @staticmethod
    def _validate_endpoint(endpoint: str) -> None:

        if not endpoint or any(
            character.isspace() for character in endpoint
        ):
            raise ValueError(
                "Endpoint must not be empty or contain whitespace"
            )

        parsed = urlsplit(endpoint)

        if parsed.scheme or parsed.netloc:
            raise ValueError(
                "Endpoint must be a relative API path"
            )

        if not parsed.path.strip("/"):
            raise ValueError(
                "Endpoint must contain a non-empty path"
            )

        if "#" in endpoint:
            raise ValueError(
                "Endpoint must not contain a fragment"
            )

        decoded_path = unquote(parsed.path)

        if any(
            segment in (".", "..")
            for segment in decoded_path.split("/")
        ):
            raise ValueError(
                "Endpoint must not contain directory traversal"
            )

    def _build_url(self, endpoint: str) -> str:

        self._validate_endpoint(endpoint)

        return f"{self._base_url}/{endpoint.lstrip('/')}"

    def get(
        self,
        endpoint: str,
        *,
        params: Any = None,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
    ) -> requests.Response:

        query_options = {"params": params} if params is not None else {}
        return self.request(
            "GET",
            endpoint,
            headers=headers,
            timeout=timeout,
            **query_options,
        )

    def delete(
        self,
        endpoint: str,
        *,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
    ) -> requests.Response:

        return self.request(
            "DELETE",
            endpoint,
            headers=headers,
            timeout=timeout,
        )

    def post(
        self,
        endpoint: str,
        *,
        json: Any = None,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
    ) -> requests.Response:

        return self.request(
            "POST",
            endpoint,
            json=json,
            headers=headers,
            timeout=timeout,
        )

    def put(
        self,
        endpoint: str,
        *,
        json: Any = None,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
    ) -> requests.Response:

        return self.request(
            "PUT",
            endpoint,
            json=json,
            headers=headers,
            timeout=timeout,
        )

    def patch(
        self,
        endpoint: str,
        *,
        json: Any = None,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
    ) -> requests.Response:

        return self.request(
            "PATCH",
            endpoint,
            json=json,
            headers=headers,
            timeout=timeout,
        )

    def request(
        self,
        method: str,
        endpoint: str,
        *,
        params: Any = None,
        headers: dict[str, str] | None = None,
        timeout: TimeoutValue | None = None,
        json: Any = None,
    ) -> requests.Response:

        if self._closed:
            raise RuntimeError(
                "HTTP client is closed"
            )

        if not isinstance(method, str):
            raise TypeError("method must be a string")

        if not method.isascii():
            raise ValueError(
                "HTTP method must contain only ASCII characters"
            )

        if not method or method != method.strip():
            raise ValueError(
                "HTTP method must not be empty or whitespace-padded"
            )

        normalized_method = method.upper()

        if normalized_method not in _SUPPORTED_HTTP_METHODS:
            raise ValueError(
                f"Unsupported HTTP method: {method!r}"
            )

        url = self._build_url(endpoint)
        self._validate_headers(headers)
        self._validate_authentication_header_collisions(
            self._authentication_strategy,
            headers,
        )

        effective_timeout = self._timeout

        if timeout is not None:
            self._validate_timeout(timeout)
            effective_timeout = timeout

        request_options: dict[str, Any] = {
            "timeout": effective_timeout,
        }

        if params is not None:
            request_options["params"] = params

        if headers is not None:
            request_options["headers"] = headers

        if json is not None:
            request_options["json"] = json

        strategy = self._authentication_strategy
        if strategy is not None:
            self._secure_authenticated_session(self._session, strategy)
            request_options["auth"] = strategy
            request_options["allow_redirects"] = False
            request_options["verify"] = True

        try:
            response = self._session.request(
                normalized_method,
                url,
                **request_options,
            )
        except requests.exceptions.RequestException as exc:
            for native_type, error_type, message in _TRANSPORT_ERRORS:
                if isinstance(exc, native_type):
                    break
            else:
                if strategy is None:
                    raise
                error_type, message = HttpTransportError, "HTTP request failed"

            if strategy is None:
                raise error_type(message) from exc
        else:
            if strategy is not None and response.next is not None:
                for name in strategy.protected_header_names:
                    response.next.headers.pop(name, None)
            return response

        # Raise after handling the native error to omit it from the chain.
        raise error_type(message) from None

    def close(self) -> None:

        if not self._closed:
            self._session.close()
            self._closed = True

    def __enter__(self) -> Self:

        if self._closed:
            raise RuntimeError(
                "HTTP client is closed"
            )

        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:

        self.close()
