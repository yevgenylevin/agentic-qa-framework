import base64

import pytest
from flask import Flask

from exercises.api_testing.service import create_app


BASIC_CHALLENGE = 'Basic realm="qa-training-api"'
API_KEY_CHALLENGE = (
    'ApiKey realm="qa-training-api", header="X-API-Key"'
)
BEARER_CHALLENGE = 'Bearer realm="qa-training-api"'


IDENTITIES = {
    "viewer": {
        "id": 101,
        "username": "synthetic_viewer",
        "roles": ["viewer"],
        "basic": (
            "synthetic-viewer-basic-user",
            "synthetic-viewer-basic-password",
        ),
        "api_key": "synthetic-viewer-api-key",
        "bearer": "synthetic-viewer-bearer-token",
    },
    "admin": {
        "id": 202,
        "username": "synthetic_admin",
        "roles": ["admin"],
        "basic": (
            "synthetic-admin-basic-user",
            "synthetic-admin-basic-password",
        ),
        "api_key": "synthetic-admin-api-key",
        "bearer": "synthetic-admin-bearer-token",
    },
}

AUTHENTICATION_CASES = {
    "basic": (
        "/auth/basic/me",
        BASIC_CHALLENGE,
    ),
    "api_key": (
        "/auth/api-key/me",
        API_KEY_CHALLENGE,
    ),
    "bearer": (
        "/auth/bearer/me",
        BEARER_CHALLENGE,
    ),
}


@pytest.fixture
def client():
    app: Flask = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _basic_header(username: str, password: str) -> str:
    encoded = base64.b64encode(
        f"{username}:{password}".encode("utf-8")
    ).decode("ascii")
    return f"Basic {encoded}"


def _headers_for(
    mechanism: str,
    identity: dict[str, object],
) -> dict[str, str]:
    if mechanism == "basic":
        username, password = identity["basic"]
        return {
            "Authorization": _basic_header(username, password),
        }
    if mechanism == "api_key":
        return {"X-API-Key": identity["api_key"]}
    return {"Authorization": f"Bearer {identity['bearer']}"}


def _assert_unauthorized(
    response,
    challenge: str,
) -> None:
    assert response.status_code == 401
    assert response.get_json() == {
        "error": {
            "code": "unauthorized",
            "message": (
                "Authentication required or invalid credentials."
            ),
        },
    }
    assert response.headers.get("WWW-Authenticate") == challenge


def _assert_no_credentials(response) -> None:
    body = response.get_data(as_text=True)
    for identity in IDENTITIES.values():
        username, password = identity["basic"]
        assert username not in body
        assert password not in body
        assert identity["api_key"] not in body
        assert identity["bearer"] not in body


@pytest.mark.parametrize(
    ("mechanism", "identity_name"),
    [
        (mechanism, identity_name)
        for mechanism in AUTHENTICATION_CASES
        for identity_name in IDENTITIES
    ],
)
def test_each_mechanism_authenticates_both_synthetic_identities(
    client,
    mechanism,
    identity_name,
):
    endpoint, _ = AUTHENTICATION_CASES[mechanism]
    identity = IDENTITIES[identity_name]

    response = client.get(
        endpoint,
        headers=_headers_for(mechanism, identity),
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert set(payload) == {"id", "username", "roles"}
    assert payload == {
        "id": identity["id"],
        "username": identity["username"],
        "roles": identity["roles"],
    }

    _assert_no_credentials(response)


@pytest.mark.parametrize("mechanism", AUTHENTICATION_CASES)
def test_missing_credentials_return_exact_401_contract(
    client,
    mechanism,
):
    endpoint, challenge = AUTHENTICATION_CASES[mechanism]

    _assert_unauthorized(client.get(endpoint), challenge)


@pytest.mark.parametrize(
    ("mechanism", "headers"),
    [
        (
            "basic",
            {
                "Authorization": _basic_header(
                    IDENTITIES["viewer"]["basic"][0],
                    "synthetic-incorrect-password",
                ),
            },
        ),
        ("api_key", {"X-API-Key": "synthetic-invalid-api-key"}),
        ("bearer", {"Authorization": "Bearer synthetic-invalid-token"}),
    ],
)
def test_incorrect_credentials_return_exact_401_contract(
    client,
    mechanism,
    headers,
):
    endpoint, challenge = AUTHENTICATION_CASES[mechanism]

    _assert_unauthorized(
        client.get(endpoint, headers=headers),
        challenge,
    )


@pytest.mark.parametrize(
    ("endpoint", "headers", "challenge"),
    [
        (
            "/auth/basic/me",
            {"Authorization": "Bearer synthetic-viewer-bearer-token"},
            BASIC_CHALLENGE,
        ),
        (
            "/auth/api-key/me",
            {"Authorization": "Bearer synthetic-viewer-bearer-token"},
            API_KEY_CHALLENGE,
        ),
        (
            "/auth/bearer/me",
            {"X-API-Key": "synthetic-viewer-api-key"},
            BEARER_CHALLENGE,
        ),
    ],
)
def test_endpoint_rejects_wrong_authentication_mechanism(
    client,
    endpoint,
    headers,
    challenge,
):
    _assert_unauthorized(
        client.get(endpoint, headers=headers),
        challenge,
    )


@pytest.mark.parametrize(
    "authorization",
    [
        "Basic !!!",
        "Basic " + base64.b64encode(b"username-without-password").decode(
            "ascii"
        ),
    ],
)
def test_malformed_basic_credentials_return_401(
    client,
    authorization,
):
    _assert_unauthorized(
        client.get(
            "/auth/basic/me",
            headers={"Authorization": authorization},
        ),
        BASIC_CHALLENGE,
    )


@pytest.mark.parametrize(
    ("endpoint", "headers", "challenge"),
    [
        (
            "/auth/basic/me",
            {
                "Authorization": _basic_header(
                    *IDENTITIES["viewer"]["basic"]
                ),
                "X-API-Key": "synthetic-viewer-api-key",
            },
            BASIC_CHALLENGE,
        ),
        (
            "/auth/api-key/me",
            {
                "Authorization": "Basic "
                + base64.b64encode(
                    b"synthetic-viewer-basic-user:"
                    b"synthetic-viewer-basic-password"
                ).decode("ascii"),
                "X-API-Key": "synthetic-viewer-api-key",
            },
            API_KEY_CHALLENGE,
        ),
        (
            "/auth/bearer/me",
            {
                "Authorization": "Bearer synthetic-viewer-bearer-token",
                "X-API-Key": "synthetic-viewer-api-key",
            },
            BEARER_CHALLENGE,
        ),
    ],
)
def test_endpoint_rejects_secondary_authentication_mechanisms(
    client,
    endpoint,
    headers,
    challenge,
):
    _assert_unauthorized(
        client.get(endpoint, headers=headers),
        challenge,
    )


@pytest.mark.parametrize(
    ("mechanism", "endpoint", "challenge"),
    [
        ("basic", "/auth/basic/me", BASIC_CHALLENGE),
        ("api_key", "/auth/api-key/me", API_KEY_CHALLENGE),
        ("bearer", "/auth/bearer/me", BEARER_CHALLENGE),
    ],
)
def test_authentication_is_request_scoped(
    client,
    mechanism,
    endpoint,
    challenge,
):
    assert client.get(
        endpoint,
        headers=_headers_for(mechanism, IDENTITIES["viewer"]),
    ).status_code == 200

    _assert_unauthorized(client.get(endpoint), challenge)

    assert client.get(
        endpoint,
        headers=_headers_for(mechanism, IDENTITIES["admin"]),
    ).status_code == 200


def test_authentication_state_isolated_between_app_instances():
    first_client = create_app().test_client()
    second_client = create_app().test_client()
    headers = _headers_for("bearer", IDENTITIES["viewer"])

    first_payload = first_client.get(
        "/auth/bearer/me",
        headers=headers,
    ).get_json()
    first_payload["roles"].append("admin")

    second_payload = second_client.get(
        "/auth/bearer/me",
        headers=headers,
    ).get_json()

    assert second_payload == {
        "id": 101,
        "username": "synthetic_viewer",
        "roles": ["viewer"],
    }
    assert first_client.get(
        "/auth/bearer/me",
        headers=headers,
    ).get_json()["roles"] == ["viewer"]


@pytest.mark.parametrize(
    ("endpoint", "expected_status"),
    [
        ("/health", 200),
        ("/users/1", 200),
        ("/headers", 200),
        ("/invalid-json", 200),
        ("/plain-text", 200),
        ("/empty", 204),
        ("/mislabelled-json", 200),
        ("/problem", 400),
        ("/items", 200),
    ],
)
def test_existing_public_endpoints_remain_unauthenticated(
    client,
    endpoint,
    expected_status,
):
    assert client.get(endpoint).status_code == expected_status

@pytest.mark.parametrize(
    "position",
    ["leading", "embedded", "trailing"],
)
def test_valid_basic_credentials_with_invalid_base64_characters(
    client,
    position,
):
    header = _basic_header(*IDENTITIES["viewer"]["basic"])
    encoded = header.split(" ", 1)[1]

    if position == "leading":
        malformed = "!" + encoded
    elif position == "embedded":
        malformed = encoded[:8] + "!" + encoded[8:]
    else:
        malformed = encoded + "!"

    response = client.get(
        "/auth/basic/me",
        headers={"Authorization": f"Basic {malformed}"},
    )

    _assert_unauthorized(response, BASIC_CHALLENGE)


TOKEN_SIGNING_KEY = b"synthetic-token-signing-key-for-flask-tests"
TOKEN_INITIAL_TIME = 1_700_000_000


class _MutableClock:
    def __init__(self) -> None:
        self.value = TOKEN_INITIAL_TIME

    def __call__(self) -> int:
        return self.value


@pytest.fixture
def token_context():
    clock = _MutableClock()
    app = create_app(signing_key=TOKEN_SIGNING_KEY, clock=clock)
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client, clock


def _issue_access_token(client, identity_name="viewer"):
    response = client.post(
        "/auth/token",
        headers=_headers_for("basic", IDENTITIES[identity_name]),
    )
    assert response.status_code == 200
    return response.get_json()["access_token"]


def test_token_issuance_has_exact_contract_and_cache_headers(token_context):
    client, _ = token_context

    response = client.post(
        "/auth/token",
        headers=_headers_for("basic", IDENTITIES["viewer"]),
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert set(payload) == {"access_token", "token_type", "expires_in"}
    assert payload["access_token"]
    assert payload["token_type"] == "Bearer"
    assert payload["expires_in"] == 300
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["Pragma"] == "no-cache"


@pytest.mark.parametrize(
    "headers",
    [
        None,
        {"Authorization": "Bearer synthetic-viewer-bearer-token"},
        {
            "Authorization": _basic_header(
                IDENTITIES["viewer"]["basic"][0],
                "synthetic-incorrect-password",
            ),
        },
        {
            "Authorization": _basic_header(
                *IDENTITIES["viewer"]["basic"]
            ),
            "X-API-Key": IDENTITIES["viewer"]["api_key"],
        },
    ],
)
def test_token_issuance_requires_unambiguous_valid_basic_authentication(
    token_context,
    headers,
):
    client, _ = token_context
    response = client.post("/auth/token", headers=headers or {})

    _assert_unauthorized(response, BASIC_CHALLENGE)
    _assert_no_credentials(response)


@pytest.mark.parametrize("identity_name", list(IDENTITIES))
def test_jwt_identity_endpoint_resolves_server_side_identity(
    token_context,
    identity_name,
):
    client, _ = token_context
    token = _issue_access_token(client, identity_name)

    response = client.get(
        "/auth/jwt/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.get_json() == {
        "id": IDENTITIES[identity_name]["id"],
        "username": IDENTITIES[identity_name]["username"],
        "roles": IDENTITIES[identity_name]["roles"],
    }


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic synthetic-credentials"},
        {"Authorization": "Bearer synthetic-invalid-jwt"},
        {"Authorization": "Bearer synthetic-viewer-bearer-token"},
    ],
)
def test_jwt_identity_rejects_missing_wrong_and_invalid_tokens(
    token_context,
    headers,
):
    client, _ = token_context
    response = client.get("/auth/jwt/me", headers=headers)

    _assert_unauthorized(response, BEARER_CHALLENGE)
    _assert_no_credentials(response)


def test_jwt_endpoint_rejects_ambiguous_api_key_and_authorization(
    token_context,
):
    client, _ = token_context
    token = _issue_access_token(client)

    response = client.get(
        "/auth/jwt/me",
        headers={
            "Authorization": f"Bearer {token}",
            "X-API-Key": IDENTITIES["viewer"]["api_key"],
        },
    )

    _assert_unauthorized(response, BEARER_CHALLENGE)


def test_expired_jwt_is_rejected_at_exact_expiration(token_context):
    client, clock = token_context
    token = _issue_access_token(client)
    clock.value += 300

    _assert_unauthorized(
        client.get(
            "/auth/jwt/me",
            headers={"Authorization": f"Bearer {token}"},
        ),
        BEARER_CHALLENGE,
    )


def test_revocation_returns_empty_204_and_only_revokes_presented_token(
    token_context,
):
    client, _ = token_context
    first_token = _issue_access_token(client)
    second_token = _issue_access_token(client)

    response = client.post(
        "/auth/token/revoke",
        headers={"Authorization": f"Bearer {first_token}"},
    )

    assert response.status_code == 204
    assert response.get_data() == b""
    _assert_unauthorized(
        client.get(
            "/auth/jwt/me",
            headers={"Authorization": f"Bearer {first_token}"},
        ),
        BEARER_CHALLENGE,
    )
    assert client.get(
        "/auth/jwt/me",
        headers={"Authorization": f"Bearer {second_token}"},
    ).status_code == 200


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic synthetic-credentials"},
        {"Authorization": "Bearer synthetic-invalid-token"},
        {
            "Authorization": "Bearer synthetic-viewer-bearer-token",
        },
    ],
)
def test_revocation_requires_a_valid_jwt_bearer(token_context, headers):
    client, _ = token_context
    response = client.post("/auth/token/revoke", headers=headers)

    _assert_unauthorized(response, BEARER_CHALLENGE)


def test_revocation_rejects_ambiguous_api_key_and_authorization(
    token_context,
):
    client, _ = token_context
    token = _issue_access_token(client)

    response = client.post(
        "/auth/token/revoke",
        headers={
            "Authorization": f"Bearer {token}",
            "X-API-Key": IDENTITIES["viewer"]["api_key"],
        },
    )

    _assert_unauthorized(response, BEARER_CHALLENGE)


def test_revocation_state_isolated_between_app_instances():
    clock = _MutableClock()
    first_app = create_app(signing_key=TOKEN_SIGNING_KEY, clock=clock)
    second_app = create_app(signing_key=TOKEN_SIGNING_KEY, clock=clock)
    first_app.config["TESTING"] = True
    second_app.config["TESTING"] = True

    with first_app.test_client() as first_client:
        token = _issue_access_token(first_client)
        assert first_client.post(
            "/auth/token/revoke",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code == 204

        with second_app.test_client() as second_client:
            response = second_client.get(
                "/auth/jwt/me",
                headers={"Authorization": f"Bearer {token}"},
            )

    assert response.status_code == 200
