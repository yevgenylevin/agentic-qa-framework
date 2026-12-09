import pytest
from requests import Response

from exercises.api_testing.response_assertions import (
    assert_status_code,
    assert_content_type,
    assert_empty_body,
)


def make_response(
    status_code=200,
    content_type="application/json",
    body=b"",
):
    response = Response()
    response.status_code = status_code
    response._content = body

    if content_type is not None:
        response.headers["Content-Type"] = content_type

    return response


@pytest.mark.parametrize(
    "status_code",
    [200, 204, 400, 404],
)
def test_matching_status_code(status_code):

    response = make_response(
        status_code=status_code
    )

    assert_status_code(response, status_code)


@pytest.mark.parametrize(
    "actual, expected",
    [
        (200, 201),
        (400, 200),
        (200, 403),
    ],
)
def test_status_code_mismatch(actual, expected):

    response = make_response(status_code=actual)

    with pytest.raises(
        AssertionError,
        match=f"Expected HTTP status {expected}, got {actual}",
    ):
        assert_status_code(response, expected)


@pytest.mark.parametrize(
    "actual, expected",
    [
        ("application/json", "application/json"),
        (
            "Application/JSON; charset=utf-8",
            "application/json",
        ),
        (
            "application/problem+json",
            "application/problem+json",
        ),
    ],
)
def test_matching_content_type(actual, expected):

    response = make_response(content_type=actual)

    assert_content_type(response, expected)


@pytest.mark.parametrize(
    "actual, expected, diagnostic",
    [
        ("text/plain", "application/json", "text/plain"),
        ("text/html", "application/json", "text/html"),
        (None, "application/json", "<missing>"),
    ],
)
def test_content_type_mismatch(
    actual,
    expected,
    diagnostic,
):

    response = make_response(content_type=actual)

    with pytest.raises(
        AssertionError,
        match=(
            f"Expected content type {expected}, "
            f"got {diagnostic}"
        ),
    ):
        assert_content_type(response, expected)


def test_empty_response_body():

    response = make_response(body=b"")

    assert_empty_body(response)


@pytest.mark.parametrize(
    "body",
    [
        b'{"id": 1}',
        b" ",
    ],
)
def test_nonempty_response_body(body):

    response = make_response(body=body)

    with pytest.raises(
        AssertionError,
        match=(
            f"Expected empty response body, "
            f"got {len(body)} bytes"
        ),
    ):
        assert_empty_body(response)