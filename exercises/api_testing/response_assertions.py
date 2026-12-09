import requests

from exercises.api_testing.response_processing import (
    get_media_type,
)


def assert_status_code(
    response: requests.Response,
    expected: int,
) -> None:

    actual = response.status_code

    if actual != expected:
        raise AssertionError(
            f"Expected HTTP status {expected}, "
            f"got {actual}"
        )


def assert_content_type(
    response: requests.Response,
    expected: str,
) -> None:

    actual = get_media_type(response)

    if actual != expected:
        raise AssertionError(
            f"Expected content type {expected}, "
            f"got {actual or '<missing>'}"
        )


def assert_empty_body(
    response: requests.Response,
) -> None:

    if response.content:
        raise AssertionError(
            f"Expected empty response body, "
            f"got {len(response.content)} bytes"
        )