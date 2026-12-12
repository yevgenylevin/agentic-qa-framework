import base64

import pytest
import requests

from exercises.api_testing.authentication import (
    ApiKeyAuthStrategy,
    AuthenticationStrategy,
    BasicAuthStrategy,
    BearerTokenAuthStrategy,
)
from exercises.file_handling.secret_value import SecretValue


def prepared_request() -> requests.PreparedRequest:
    return requests.Request(
        "GET",
        "https://example.test/resource",
    ).prepare()


def test_basic_auth_uses_requests_basic_auth_primitive():
    strategy = BasicAuthStrategy(
        SecretValue("qa-user"),
        SecretValue("synthetic-password"),
    )

    assert isinstance(strategy, AuthenticationStrategy)
    request = strategy(prepared_request())

    expected_credentials = base64.b64encode(
        b"qa-user:synthetic-password"
    ).decode("ascii")
    assert request.headers["Authorization"] == (
        f"Basic {expected_credentials}"
    )


def test_api_key_auth_writes_configured_header():
    strategy = ApiKeyAuthStrategy(
        SecretValue("synthetic-api-key"),
        header_name="X-Client-Key",
    )
    request = strategy(prepared_request())

    assert request.headers["X-Client-Key"] == "synthetic-api-key"
    assert strategy.header_names == frozenset({"x-client-key"})


def test_bearer_auth_writes_authorization_header():
    strategy = BearerTokenAuthStrategy(
        SecretValue("synthetic.token_123+/=")
    )
    request = strategy(prepared_request())

    assert request.headers["Authorization"] == (
        "Bearer synthetic.token_123+/="
    )


@pytest.mark.parametrize(
    "factory, secret",
    [
        pytest.param(
            lambda secret: BasicAuthStrategy(
                secret,
                SecretValue("synthetic-password"),
            ),
            "user:part",
            id="basic-username-colon",
        ),
        pytest.param(
            lambda secret: BasicAuthStrategy(
                SecretValue("qa-user"),
                secret,
            ),
            "bad\npassword",
            id="basic-password-control-character",
        ),
        pytest.param(
            lambda secret: BearerTokenAuthStrategy(secret),
            "bad token",
            id="bearer-whitespace",
        ),
        pytest.param(
            lambda secret: ApiKeyAuthStrategy(secret),
            "bad\r\nkey",
            id="api-key-control-character",
        ),
    ],
)
def test_malformed_authentication_values_are_redacted(
    factory,
    secret,
):
    credential = SecretValue(secret)

    with pytest.raises(ValueError) as exc_info:
        factory(credential)

    assert secret not in str(exc_info.value)


def test_api_key_header_syntax_is_validated_without_secret_disclosure():
    secret = "synthetic-api-key"

    with pytest.raises(ValueError) as exc_info:
        ApiKeyAuthStrategy(
            SecretValue(secret),
            header_name="Bad Header",
        )

    assert secret not in str(exc_info.value)
    assert "Bad Header" not in str(exc_info.value)


def test_strategies_require_secret_value_objects():
    with pytest.raises(TypeError, match="SecretValue"):
        BearerTokenAuthStrategy("synthetic-token")


def test_strategy_string_and_repr_are_redacted():
    credentials = (
        "synthetic-user",
        "synthetic-password",
        "synthetic-api-key",
        "synthetic-bearer-token",
    )
    strategies = [
        BasicAuthStrategy(
            SecretValue(credentials[0]),
            SecretValue(credentials[1]),
        ),
        ApiKeyAuthStrategy(SecretValue(credentials[2])),
        BearerTokenAuthStrategy(SecretValue(credentials[3])),
    ]

    for strategy in strategies:
        output = f"{strategy} {strategy!r}"
        assert "[REDACTED]" in output
        assert all(credential not in output for credential in credentials)


@pytest.mark.parametrize(
    "header_name",
    [
        "Authorization",
        "pRoXy-AuThOrIzAtIoN",
        "Host",
        "Content-Length",
        "Transfer-Encoding",
        "Connection",
        "Proxy-Connection",
        "Keep-Alive",
        "Upgrade",
        "TE",
        "Trailer",
        "Cookie",
    ],
)
def test_reserved_api_key_headers_are_rejected(header_name):
    secret = "synthetic-api-key"

    with pytest.raises(ValueError, match="reserved") as exc_info:
        ApiKeyAuthStrategy(
            SecretValue(secret),
            header_name=header_name,
        )

    assert secret not in str(exc_info.value)


def test_api_key_header_name_is_read_only():
    strategy = ApiKeyAuthStrategy(
        SecretValue("synthetic-key"),
        header_name="X-Client-Key",
    )

    with pytest.raises(AttributeError):
        strategy.header_name = "Host"

    assert strategy.header_name == "X-Client-Key"

    request = strategy(prepared_request())
    assert request.headers["X-Client-Key"] == "synthetic-key"
    assert "Host" not in request.headers
