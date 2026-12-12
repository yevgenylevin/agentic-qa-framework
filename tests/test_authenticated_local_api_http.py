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


def test_jwt_token_lifecycle_over_loopback_http(api_client_factory):
    basic_client = api_client_factory(
        BasicAuthStrategy(
            SecretValue("synthetic-viewer-basic-user"),
            SecretValue("synthetic-viewer-basic-password"),
        )
    )

    issued = basic_client.post("/auth/token")

    assert issued.status_code == 200
    assert issued.json()["token_type"] == "Bearer"
    assert issued.json()["expires_in"] == 300
    assert issued.headers["Cache-Control"] == "no-store"
    assert issued.headers["Pragma"] == "no-cache"

    bearer_client = api_client_factory(
        BearerTokenAuthStrategy(
            SecretValue(issued.json()["access_token"])
        )
    )
    identity = bearer_client.get("/auth/jwt/me")

    assert identity.status_code == 200
    assert identity.json() == {
        "id": 101,
        "username": "synthetic_viewer",
        "roles": ["viewer"],
    }

    revoked = bearer_client.post("/auth/token/revoke")

    assert revoked.status_code == 204
    assert revoked.content == b""
    rejected = bearer_client.get("/auth/jwt/me")
    assert rejected.status_code == 401
    assert rejected.headers["WWW-Authenticate"] == (
        'Bearer realm="qa-training-api"'
    )


def _resource_client(api_client_factory, username, password):
    basic = api_client_factory(
        BasicAuthStrategy(SecretValue(username), SecretValue(password))
    )
    issued = basic.post("/auth/token")
    assert issued.status_code == 200
    return api_client_factory(
        BearerTokenAuthStrategy(SecretValue(issued.json()["access_token"]))
    )


def test_viewer_ownership_and_delete_permission_over_loopback_http(
    api_client_factory,
):
    viewer = _resource_client(
        api_client_factory,
        "synthetic-viewer-2-basic-user",
        "synthetic-viewer-2-basic-password",
    )
    url = "/auth/resources/2"

    readable = viewer.get(url)
    assert readable.status_code == 200
    assert readable.json() == {"id": 2, "owner_id": 303, "name": "Second viewer resource"}

    for denied in (viewer.get("/auth/resources/1"), viewer.delete(url)):
        assert denied.status_code == 403
        assert denied.json() == {
            "error": {"code": "forbidden", "message": "Insufficient permissions."},
        }
        assert "WWW-Authenticate" not in denied.headers


def test_admin_deletes_foreign_resource_over_loopback_http(api_client_factory):
    admin = _resource_client(
        api_client_factory,
        "synthetic-admin-basic-user",
        "synthetic-admin-basic-password",
    )
    url = "/auth/resources/1"

    deleted = admin.delete(url)

    assert deleted.status_code == 204
    assert deleted.content == b""
    missing = admin.get(url)
    assert missing.status_code == 404
    assert missing.json() == {
        "error": {
            "code": "not_found",
            "message": "Protected resource was not found.",
        },
    }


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
