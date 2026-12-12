import base64

import jwt
import pytest
from flask import Flask

from exercises.api_testing.server_authentication import SyntheticIdentity
from exercises.api_testing.service import create_app
from exercises.api_testing.token_manager import TokenManager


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
    "viewer_2": {
        "id": 303,
        "username": "synthetic_viewer_2",
        "roles": ["viewer"],
        "basic": (
            "synthetic-viewer-2-basic-user",
            "synthetic-viewer-2-basic-password",
        ),
        "api_key": "synthetic-viewer-2-api-key",
        "bearer": "synthetic-viewer-2-bearer-token",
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
def test_each_mechanism_authenticates_all_synthetic_identities(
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


RESOURCE_PATH = "/auth/resources"
EXPECTED_RESOURCES = {
    1: {"id": 1, "owner_id": 101, "name": "Viewer resource"},
    2: {"id": 2, "owner_id": 303, "name": "Second viewer resource"},
    3: {"id": 3, "owner_id": 202, "name": "Administrator resource"},
}


def _bearer_headers(token):
    return {"Authorization": f"Bearer {token}"}


def _assert_forbidden(response):
    assert response.status_code == 403
    assert response.get_json() == {
        "error": {"code": "forbidden", "message": "Insufficient permissions."},
    }
    assert "WWW-Authenticate" not in response.headers


def _assert_resource_not_found(response):
    assert response.status_code == 404
    assert response.get_json() == {
        "error": {
            "code": "not_found",
            "message": "Protected resource was not found.",
        },
    }
    assert "WWW-Authenticate" not in response.headers


@pytest.mark.parametrize(
    ("identity", "resource_id"),
    [("viewer", 1), ("viewer_2", 2), ("admin", 1), ("admin", 2), ("admin", 3)],
)
def test_authorized_read_returns_exact_resource(client, identity, resource_id):
    headers = _bearer_headers(_issue_access_token(client, identity))

    response = client.get(f"{RESOURCE_PATH}/{resource_id}", headers=headers)

    assert response.status_code == 200
    payload = response.get_json()
    assert payload == EXPECTED_RESOURCES[resource_id]
    assert type(payload["id"]) is int
    assert type(payload["owner_id"]) is int


@pytest.mark.parametrize(
    ("identity", "foreign_id"), [("viewer", 2), ("viewer_2", 1), ("viewer", 3)]
)
def test_viewer_get_distinguishes_foreign_and_missing_resources(
    client, identity, foreign_id
):
    headers = _bearer_headers(_issue_access_token(client, identity))

    _assert_forbidden(client.get(f"{RESOURCE_PATH}/{foreign_id}", headers=headers))
    _assert_resource_not_found(client.get(f"{RESOURCE_PATH}/999", headers=headers))


@pytest.mark.parametrize("resource_id", [1, 2, 3])
def test_viewer_delete_is_forbidden_and_preserves_resource(client, resource_id):
    url = f"{RESOURCE_PATH}/{resource_id}"
    viewer = _bearer_headers(_issue_access_token(client, "viewer"))
    admin = _bearer_headers(_issue_access_token(client, "admin"))

    _assert_forbidden(client.delete(url, headers=viewer))

    after = client.get(url, headers=admin)
    assert after.status_code == 200
    assert after.get_json() == EXPECTED_RESOURCES[resource_id]


@pytest.mark.parametrize("resource_id", [1, 2, 3])
def test_admin_can_delete_any_resource_once(client, resource_id):
    url = f"{RESOURCE_PATH}/{resource_id}"
    headers = _bearer_headers(_issue_access_token(client, "admin"))

    deleted = client.delete(url, headers=headers)

    assert deleted.status_code == 204
    assert deleted.get_data() == b""
    _assert_resource_not_found(client.get(url, headers=headers))
    _assert_resource_not_found(client.delete(url, headers=headers))


def test_delete_checks_role_before_lookup(client):
    url = f"{RESOURCE_PATH}/999"
    viewer = _bearer_headers(_issue_access_token(client, "viewer"))
    admin = _bearer_headers(_issue_access_token(client, "admin"))

    _assert_forbidden(client.delete(url, headers=viewer))
    _assert_resource_not_found(client.delete(url, headers=admin))


@pytest.mark.parametrize("method", ["GET", "DELETE"])
@pytest.mark.parametrize(
    "credential",
    [
        "missing", "invalid", "expired", "revoked", "basic", "api_key",
        "bearer", "jwt_with_api_key", "duplicate_authorization",
    ],
)
def test_resources_reject_non_jwt_inactive_and_ambiguous_credentials(
    token_context, method, credential
):
    client, clock = token_context
    admin = IDENTITIES["admin"]
    if credential == "missing":
        headers = {}
    elif credential == "invalid":
        headers = _bearer_headers("synthetic-invalid-jwt")
    elif credential in AUTHENTICATION_CASES:
        headers = _headers_for(credential, admin)
    else:
        headers = _bearer_headers(_issue_access_token(client, "admin"))
        if credential == "expired":
            clock.value += 300
        elif credential == "revoked":
            revoked = client.post("/auth/token/revoke", headers=headers)
            assert revoked.status_code == 204
        elif credential == "jwt_with_api_key":
            headers["X-API-Key"] = ""
        elif credential == "duplicate_authorization":
            headers = [*headers.items(), *headers.items()]

    for resource_id in (1, 999):
        response = client.open(
            f"{RESOURCE_PATH}/{resource_id}", method=method, headers=headers
        )
        _assert_unauthorized(response, BEARER_CHALLENGE)

    fresh = _bearer_headers(_issue_access_token(client, "admin"))
    after = client.get(f"{RESOURCE_PATH}/1", headers=fresh)
    assert after.status_code == 200
    assert after.get_json() == EXPECTED_RESOURCES[1]


@pytest.mark.parametrize("method", ["GET", "DELETE"])
@pytest.mark.parametrize("spoof_source", ["header", "query", "body", "jwt"])
def test_client_supplied_identity_and_roles_grant_no_permissions(
    token_context, method, spoof_source
):
    client, _ = token_context
    token = _issue_access_token(client, "viewer")
    url = f"{RESOURCE_PATH}/2"
    options = {}
    headers = _bearer_headers(token)
    if spoof_source == "header":
        headers.update({"X-Role": "admin", "X-User-ID": "303"})
    elif spoof_source == "query":
        options["query_string"] = {"role": "admin", "owner_id": "303"}
    elif spoof_source == "body":
        options["json"] = {"role": "admin", "owner_id": 303}
    else:
        claims = jwt.decode(
            token, TOKEN_SIGNING_KEY, algorithms=["HS256"],
            options={"verify_exp": False, "verify_aud": False},
        )
        claims.update(role="admin", roles=["admin"], owner_id=303)
        signed_token = jwt.encode(claims, TOKEN_SIGNING_KEY, algorithm="HS256")
        headers = _bearer_headers(signed_token)

    rejected = client.open(url, method=method, headers=headers, **options)

    _assert_forbidden(rejected)
    own_resource = client.get(f"{RESOURCE_PATH}/1", headers=headers, **options)
    assert own_resource.status_code == 200
    assert own_resource.get_json() == EXPECTED_RESOURCES[1]
    admin = _bearer_headers(_issue_access_token(client, "admin"))
    assert client.get(url, headers=admin).get_json() == EXPECTED_RESOURCES[2]


def test_authenticated_unknown_role_cannot_access_protected_resources():
    identity = SyntheticIdentity(101, "unknown_role_user", ("tester",))
    manager = TokenManager([identity])
    client = create_app(token_manager=manager).test_client()
    headers = _bearer_headers(manager.issue_token(101).access_token.reveal())

    assert client.get("/auth/jwt/me", headers=headers).status_code == 200
    for resource_id in (1, 999):
        url = f"{RESOURCE_PATH}/{resource_id}"
        _assert_forbidden(client.get(url, headers=headers))
        _assert_forbidden(client.delete(url, headers=headers))


def test_protected_resource_state_is_separate_from_other_apps_and_public_items():
    first = create_app().test_client()
    second = create_app().test_client()
    first_admin = _bearer_headers(_issue_access_token(first, "admin"))
    second_admin = _bearer_headers(_issue_access_token(second, "admin"))
    url = f"{RESOURCE_PATH}/1"
    item = {"name": "Public item", "quantity": 1, "status": "active"}
    created = first.post("/items", json=item)
    assert created.status_code == 201
    assert created.get_json() == {"id": 1, **item}

    assert first.delete(url, headers=first_admin).status_code == 204

    _assert_resource_not_found(first.get(url, headers=first_admin))
    separate_resource = second.get(url, headers=second_admin)
    assert separate_resource.status_code == 200
    assert separate_resource.get_json() == EXPECTED_RESOURCES[1]
    public_item = first.get("/items/1")
    assert public_item.status_code == 200
    assert public_item.get_json() == {"id": 1, **item}


def test_malformed_admin_jwt_is_rejected_without_changing_resource_state(client):
    token = _issue_access_token(client, "admin")
    url = f"{RESOURCE_PATH}/1"

    rejected = client.delete(url, headers=_bearer_headers(token + "!"))

    _assert_unauthorized(rejected, BEARER_CHALLENGE)
    if token in rejected.get_data(as_text=True):
        pytest.fail("The rejection body exposed the access token", pytrace=False)
    current = client.get(url, headers=_bearer_headers(token))
    assert current.status_code == 200
    assert current.get_json() == EXPECTED_RESOURCES[1]
