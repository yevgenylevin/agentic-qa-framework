from types import TracebackType
from typing import Self
from urllib.parse import unquote, urlsplit

import requests


class HttpClient:

    def __init__(
        self,
        base_url: str,
        timeout: float = 5.0,
    ) -> None:

        self._base_url = self._normalize_base_url(base_url)
        self._timeout = timeout
        self._session = requests.Session()
        self._closed = False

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
    ) -> requests.Response:

        if self._closed:
            raise RuntimeError(
                "HTTP client is closed"
            )

        url = self._build_url(endpoint)

        return self._session.get(
            url,
            timeout=self._timeout,
        )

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