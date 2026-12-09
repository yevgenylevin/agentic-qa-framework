import pytest
from requests import Response

from exercises.api_testing.response_processing import (
    get_media_type,
    is_json_media_type,
    parse_json_response,
    UnexpectedContentTypeError,
    InvalidJsonError,
)


@pytest.fixture
def response_factory():

    def create_response(
        status_code=200,
        content_type="application/json",
        body=b"",
    ):
        response = Response()

        response.status_code = status_code
        response.encoding = "utf-8"
        response._content = body

        if content_type is not None:
            response.headers["Content-Type"] = content_type

        return response

    return create_response


@pytest.mark.parametrize(
    "content_type, expected",
    [
        ("application/json", "application/json"),
        ("application/json; charset=utf-8", "application/json"),
        ("Application/JSON", "application/json"),
        (" application/json ", "application/json"),
        ("text/html; charset=utf-8", "text/html"),
        ("application/problem+json", "application/problem+json"),
        (None, ""),
        ("", ""),
    ],
)
def test_media_type_normalization(
    response_factory,
    content_type,
    expected,
):
    response = response_factory(
        content_type=content_type
    )

    assert get_media_type(response) == expected


@pytest.mark.parametrize(
    "media_type, expected",
    [
        ("application/json", True),
        ("application/problem+json", True),
        ("application/vnd.api+json", True),
        ("text/plain", False),
        ("text/html", False),
        ("application/xml", False),
        ("text/json", False),
        ("", False),
    ],
)
def test_json_media_type_detection(media_type, expected):

    assert is_json_media_type(media_type) is expected


@pytest.mark.parametrize(
    "body, expected",
    [
        (b'{"id": 1}', {"id": 1}),
        (b'[1, 2, 3]', [1, 2, 3]),
        (b'"healthy"', "healthy"),
        (b"42", 42),
        (b"true", True),
        (b"null", None),
    ],
)
def test_valid_json_payloads(
    response_factory,
    body,
    expected,
):
    response = response_factory(body=body)

    actual = parse_json_response(response)

    assert actual == expected
    assert type(actual) is type(expected)


@pytest.mark.parametrize(
    "body",
    [
        b'{"id": }',
        b"",
        b"not JSON",
        b'{"id": 1',
        b'{"id": 1,}',
    ],
)
def test_invalid_json_payloads(response_factory, body):

    response = response_factory(body=body)

    with pytest.raises(
        InvalidJsonError,
        match="Response body contains invalid JSON",
    ):
        parse_json_response(response)


@pytest.mark.parametrize(
    "content_type",
    [
        "text/plain",
        "text/html",
        "application/xml",
        None,
        "",
    ],
)
def test_unexpected_content_type(
    response_factory,
    content_type,
):
    response = response_factory(
        content_type=content_type,
        body=b'{"status": "healthy"}',
    )

    with pytest.raises(
        UnexpectedContentTypeError,
        match="Expected JSON content type",
    ):
        parse_json_response(response)


def test_json_error_response(response_factory):

    response = response_factory(
        status_code=400,
        content_type="application/problem+json",
        body=b'{"title": "Bad Request", "status": 400}',
    )

    payload = parse_json_response(response)

    assert response.status_code == 400
    assert response.ok is False

    assert payload == {
        "title": "Bad Request",
        "status": 400,
    }


def test_json_parsing_exception_chain(response_factory):

    response = response_factory(body=b'{"id": }')

    with pytest.raises(InvalidJsonError) as exc_info:
        parse_json_response(response)

    from requests.exceptions import JSONDecodeError

    assert isinstance(
        exc_info.value.__cause__,
        JSONDecodeError,
    )