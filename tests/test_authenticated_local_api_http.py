import pytest

from exercises.api_testing.authentication import (
    ApiKeyAuthStrategy,
    BasicAuthStrategy,
    BearerTokenAuthStrategy,
)
from exercises.file_handling.secret_value import SecretValue


@pytest.mark.parametrize(
    ("endpoint", "strategy", "expected_identity"),
    [
        (
            "/auth/basic/me",
            BasicAuthStrategy(
                SecretValue("synthetic-viewer-basic-user"),
                SecretValue("synthetic-viewer-basic-password"),
            ),
            {
                "id": 101,
                "username": "synthetic_viewer",
                "roles": ["viewer"],
            },
        ),
        (
            "/auth/api-key/me",
            ApiKeyAuthStrategy(
                SecretValue("synthetic-admin-api-key")
            ),
            {
                "id": 202,
                "username": "synthetic_admin",
                "roles": ["admin"],
            },
        ),
        (
            "/auth/bearer/me",
            BearerTokenAuthStrategy(
                SecretValue("synthetic-viewer-bearer-token")
            ),
            {
                "id": 101,
                "username": "synthetic_viewer",
                "roles": ["viewer"],
            },
        ),
    ],
)
def test_client_authentication_strategies_over_loopback_http(
    api_client_factory,
    endpoint,
    strategy,
    expected_identity,
):
    client = api_client_factory(strategy)

    response = client.get(endpoint)

    assert response.status_code == 200
    assert response.json() == expected_identity

def test_live_http_authentication_isolation(api_client_factory):
    endpoint = "/auth/bearer/me"

    authenticated = api_client_factory(
        BearerTokenAuthStrategy(
            SecretValue("synthetic-viewer-bearer-token")
        )
    )
    unauthenticated = api_client_factory()

    assert authenticated.get(endpoint).status_code == 200

    response = unauthenticated.get(endpoint)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == (
        'Bearer realm="qa-training-api"'
    )
    assert response.json() == {
        "error": {
            "code": "unauthorized",
            "message": "Authentication required or invalid credentials.",
        },
    }

    assert authenticated.get(endpoint).status_code == 200


def test_client_factory_closes_session_on_construction_failure(
    api_client_factory,
    monkeypatch,
):
    from unittest.mock import Mock
    import requests

    session = requests.Session()
    close = Mock(wraps=session.close)
    monkeypatch.setattr(session, "close", close)

    monkeypatch.setattr(
        requests,
        "Session",
        lambda: session,
    )

    with pytest.raises(TypeError, match="authentication_strategy"):
        api_client_factory(object())

    close.assert_called_once()
