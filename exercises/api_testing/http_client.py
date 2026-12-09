from types import TracebackType
from typing import Self

import requests


class HttpClient:

    def __init__(
        self,
        base_url: str,
        timeout: float = 5.0,
    ) -> None:

        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        self._session = requests.Session()
        self._closed = False

    def get(
        self,
        endpoint: str,
    ) -> requests.Response:

        if self._closed:
            raise RuntimeError(
                "HTTP client is closed"
            )

        url = f"{self._base_url}/{endpoint.lstrip('/')}"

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