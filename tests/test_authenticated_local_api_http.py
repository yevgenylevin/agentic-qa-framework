import base64
import logging

import pytest

from exercises.api_testing.authentication import (
    ApiKeyAuthStrategy,
    BasicAuthStrategy,
    BearerTokenAuthStrategy,
)
from exercises.file_handling.secret_value import SecretValue


PROTECTED_RESOURCE_PATH = "/auth/resources/{resource_id}"


@pytest.mark.parametrize(
    ("endpoint", "strategy", "expected_identity", "challenge"),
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
            'Basic realm="qa-training-api"',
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
            'ApiKey realm="qa-training-api", header="X-API-Key"',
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
            'Bearer realm="qa-training-api"',
        ),
    ],
)
def test_client_authentication_strategies_over_loopback_http(
    api_client_factory,
    openapi_validator,
    endpoint,
    strategy,
    expected_identity,
    challenge,
):
    client = api_client_factory(strategy)

    response = client.get(endpoint)

    assert openapi_validator.assert_response(
        response, path=endpoint, method="get", expected_status=200
    ) == expected_identity

    rejected = api_client_factory().get(endpoint)
    assert openapi_validator.assert_response(
        rejected, path=endpoint, method="get", expected_status=401
    ) == {
        "error": {
            "code": "unauthorized",
            "message": "Authentication required or invalid credentials.",
        },
    }
    assert rejected.headers["WWW-Authenticate"] == challenge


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


def test_jwt_token_lifecycle_over_loopback_http(api_client_factory, openapi_validator):
    basic_client = api_client_factory(
        BasicAuthStrategy(
            SecretValue("synthetic-viewer-basic-user"),
            SecretValue("synthetic-viewer-basic-password"),
        )
    )

    issued = basic_client.post("/auth/token")

    issued_payload = openapi_validator.assert_response(
        issued, path="/auth/token", method="post", expected_status=200
    )
    assert issued_payload["token_type"] == "Bearer"
    assert issued_payload["expires_in"] == 300
    assert issued.headers["Cache-Control"] == "no-store"
    assert issued.headers["Pragma"] == "no-cache"

    bearer_client = api_client_factory(
        BearerTokenAuthStrategy(
            SecretValue(issued_payload["access_token"])
        )
    )
    identity = bearer_client.get("/auth/jwt/me")

    assert openapi_validator.assert_response(
        identity, path="/auth/jwt/me", method="get", expected_status=200
    ) == {
        "id": 101,
        "username": "synthetic_viewer",
        "roles": ["viewer"],
    }

    revoked = bearer_client.post("/auth/token/revoke")

    assert openapi_validator.assert_response(
        revoked, path="/auth/token/revoke", method="post", expected_status=204
    ) is None
    rejected = bearer_client.get("/auth/jwt/me")
    openapi_validator.assert_response(
        rejected, path="/auth/jwt/me", method="get", expected_status=401
    )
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
    api_client_factory, openapi_validator,
):
    viewer = _resource_client(
        api_client_factory,
        "synthetic-viewer-2-basic-user",
        "synthetic-viewer-2-basic-password",
    )
    url = "/auth/resources/2"

    readable = viewer.get(url)
    assert openapi_validator.assert_response(
        readable, path=PROTECTED_RESOURCE_PATH, method="get", expected_status=200
    ) == {"id": 2, "owner_id": 303, "name": "Second viewer resource"}

    for method, denied in (("get", viewer.get("/auth/resources/1")), ("delete", viewer.delete(url))):
        assert openapi_validator.assert_response(
            denied, path=PROTECTED_RESOURCE_PATH, method=method, expected_status=403
        ) == {
            "error": {"code": "forbidden", "message": "Insufficient permissions."},
        }
        assert "WWW-Authenticate" not in denied.headers


def test_admin_deletes_foreign_resource_over_loopback_http(api_client_factory, openapi_validator):
    admin = _resource_client(
        api_client_factory,
        "synthetic-admin-basic-user",
        "synthetic-admin-basic-password",
    )
    url = "/auth/resources/1"

    deleted = admin.delete(url)

    assert openapi_validator.assert_response(
        deleted, path=PROTECTED_RESOURCE_PATH, method="delete", expected_status=204
    ) is None
    missing = admin.get(url)
    assert openapi_validator.assert_response(
        missing, path=PROTECTED_RESOURCE_PATH, method="get", expected_status=404
    ) == {
        "error": {
            "code": "not_found",
            "message": "Protected resource was not found.",
        },
    }


def test_rejected_requests_preserve_resource_and_keep_credentials_out_of_logs(
    api_client_factory, caplog
):
    username = "synthetic-viewer-basic-user"
    password = "synthetic-viewer-basic-password"
    basic = api_client_factory(
        BasicAuthStrategy(SecretValue(username), SecretValue(password))
    )
    invalid_bearer = "synthetic-rejected-bearer-value"
    rejected_client = api_client_factory(
        BearerTokenAuthStrategy(SecretValue(invalid_bearer))
    )
    url = "/auth/resources/1"

    with caplog.at_level(logging.INFO, logger="werkzeug"):
        issued = basic.post("/auth/token")
        assert issued.status_code == 200
        access_token = issued.json()["access_token"]
        viewer = api_client_factory(BearerTokenAuthStrategy(SecretValue(access_token)))
        unauthorized = rejected_client.delete(url)
        forbidden = viewer.delete(url)
        preserved = viewer.get(url)

    assert unauthorized.status_code == 401
    assert forbidden.status_code == 403
    assert preserved.status_code == 200
    assert preserved.json() == {"id": 1, "owner_id": 101, "name": "Viewer resource"}
    assert any(
        record.name == "werkzeug" and url in record.getMessage()
        for record in caplog.records
    )
    basic_payload = base64.b64encode(f"{username}:{password}".encode()).decode()
    diagnostics = (caplog.text, unauthorized.text, forbidden.text)
    secrets = (username, password, basic_payload, access_token, invalid_bearer)
    if any(secret in diagnostic for diagnostic in diagnostics for secret in secrets):
        pytest.fail("A rejection body or access log exposed credentials", pytrace=False)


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


def test_integrated_authentication_and_authorization_lifecycle(
    api_client_factory, openapi_validator
):
    viewer_a = _resource_client(
        api_client_factory,
        "synthetic-viewer-basic-user",
        "synthetic-viewer-basic-password",
    )
    viewer_b = _resource_client(
        api_client_factory,
        "synthetic-viewer-basic-user",
        "synthetic-viewer-basic-password",
    )
    admin = _resource_client(
        api_client_factory,
        "synthetic-admin-basic-user",
        "synthetic-admin-basic-password",
    )
    public = api_client_factory()

    url = "/auth/resources/1"
    expected = {
        "id": 1,
        "owner_id": 101,
        "name": "Viewer resource",
    }

    item = {
        "name": "Integration item",
        "quantity": 1,
        "status": "active",
    }
    created = public.post("/items", json=item)
    assert created.status_code == 201
    item_id = created.json()["id"]

    def check(response, method, status):
        return openapi_validator.assert_response(
            response,
            path=PROTECTED_RESOURCE_PATH,
            method=method,
            expected_status=status,
        )

    assert check(viewer_a.get(url), "get", 200) == expected
    assert check(viewer_b.get(url), "get", 200) == expected
    assert check(admin.get(url), "get", 200) == expected

    denied = viewer_a.delete(url)
    check(denied, "delete", 403)
    assert "WWW-Authenticate" not in denied.headers
    assert check(admin.get(url), "get", 200) == expected

    revoked = viewer_a.post("/auth/token/revoke")
    assert openapi_validator.assert_response(
        revoked,
        path="/auth/token/revoke",
        method="post",
        expected_status=204,
    ) is None

    rejected = viewer_a.get(url)
    check(rejected, "get", 401)
    assert rejected.headers["WWW-Authenticate"] == (
        'Bearer realm="qa-training-api"'
    )

    assert check(viewer_b.get(url), "get", 200) == expected
    assert check(admin.get(url), "get", 200) == expected

    check(viewer_a.delete(url), "delete", 401)
    assert check(admin.get(url), "get", 200) == expected

    assert check(admin.delete(url), "delete", 204) is None
    check(viewer_b.get(url), "get", 404)
    check(viewer_a.get(url), "get", 401)

    identity = viewer_b.get("/auth/jwt/me")
    assert openapi_validator.assert_response(
        identity,
        path="/auth/jwt/me",
        method="get",
        expected_status=200,
    ) == {
        "id": 101,
        "username": "synthetic_viewer",
        "roles": ["viewer"],
    }

    preserved = public.get(f"/items/{item_id}")
    assert preserved.status_code == 200
    assert preserved.json() == {"id": item_id, **item}

    assert public.delete(f"/items/{item_id}").status_code == 204
    assert public.get("/items").json() == []


def test_authenticated_transport_failure_diagnostics(
    api_client_factory, monkeypatch, caplog
):
    import json
    import secrets
    import traceback

    import requests

    from exercises.api_testing.http_exceptions import HttpConnectionError
    from exercises.diagnostics.event_logger import LOGGER_NAME, emit_event
    from exercises.diagnostics.events import Phase
    from exercises.diagnostics.failures import summarize_failure
    from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome

    sentinel = secrets.token_hex(24)

    client = api_client_factory(
        BearerTokenAuthStrategy(SecretValue(sentinel))
    )

    observed = []

    def broken_send(session, request, **kwargs):
        observed.append(
            request.headers.get("Authorization")
            == f"Bearer {sentinel}"
        )

        raise requests.exceptions.ConnectionError(
            f"Synthetic transport failure: {sentinel}",
            request=request,
        )

    monkeypatch.setattr(requests.Session, "send", broken_send)

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        with pytest.raises(HttpConnectionError) as captured:
            client.get("/auth/bearer/me")

        error = captured.value

        emit_event(
            PhaseEvent(
                phase=Phase.CALL,
                outcome=PhaseOutcome.FAILED,
                duration_ms=0,
                failure=summarize_failure(error),
            )
        )

    assert observed == [True]

    records = [
        record for record in caplog.records
        if record.name == LOGGER_NAME
    ]

    assert len(records) == 1

    diagnostic_surfaces = (
        str(error),
        repr(error),
        "".join(traceback.format_exception(error)),
        caplog.text,
        json.dumps(records[0].qa_event),
    )

    if any(sentinel in value for value in diagnostic_surfaces):
        pytest.fail(
            "Authenticated transport diagnostics exposed credentials",
            pytrace=False,
        )

    assert error.__cause__ is None
    assert error.__context__ is None
    assert records[0].qa_event["phase"] == "call"
    assert records[0].qa_event["outcome"] == "failed"
    assert records[0].exc_info is None
