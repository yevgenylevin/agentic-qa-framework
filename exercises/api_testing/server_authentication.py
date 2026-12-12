"""Synthetic local API identities and authentication verification.

The application-specific API-key challenge is
``ApiKey realm="qa-training-api", header="X-API-Key"``.
"""

import hmac
from dataclasses import dataclass, field

from werkzeug.datastructures import Authorization


@dataclass(frozen=True, slots=True)
class SyntheticIdentity:
    id: int
    username: str
    roles: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _SyntheticPrincipal:
    identity: SyntheticIdentity
    basic_username: str = field(repr=False)
    basic_password: str = field(repr=False)
    api_key: str = field(repr=False)
    bearer_token: str = field(repr=False)


_PRINCIPALS = (
    _SyntheticPrincipal(
        identity=SyntheticIdentity(
            id=101,
            username="synthetic_viewer",
            roles=("viewer",),
        ),
        basic_username="synthetic-viewer-basic-user",
        basic_password="synthetic-viewer-basic-password",
        api_key="synthetic-viewer-api-key",
        bearer_token="synthetic-viewer-bearer-token",
    ),
    _SyntheticPrincipal(
        identity=SyntheticIdentity(
            id=202,
            username="synthetic_admin",
            roles=("admin",),
        ),
        basic_username="synthetic-admin-basic-user",
        basic_password="synthetic-admin-basic-password",
        api_key="synthetic-admin-api-key",
        bearer_token="synthetic-admin-bearer-token",
    ),
    _SyntheticPrincipal(
        identity=SyntheticIdentity(
            id=303,
            username="synthetic_viewer_2",
            roles=("viewer",),
        ),
        basic_username="synthetic-viewer-2-basic-user",
        basic_password="synthetic-viewer-2-basic-password",
        api_key="synthetic-viewer-2-api-key",
        bearer_token="synthetic-viewer-2-bearer-token",
    ),
)

BASIC_CHALLENGE = 'Basic realm="qa-training-api"'
API_KEY_CHALLENGE = (
    'ApiKey realm="qa-training-api", header="X-API-Key"'
)
BEARER_CHALLENGE = 'Bearer realm="qa-training-api"'


def authenticate_basic(
    authorization: Authorization | None,
    *,
    api_key_present: bool,
) -> SyntheticIdentity | None:
    if (
        api_key_present
        or authorization is None
        or authorization.type.lower() != "basic"
    ):
        return None

    username = authorization.username
    password = authorization.password
    if not isinstance(username, str) or not isinstance(password, str):
        return None

    matched_identity = None
    for principal in _PRINCIPALS:
        username_matches = _matches_secret(
            username,
            principal.basic_username,
        )
        password_matches = _matches_secret(
            password,
            principal.basic_password,
        )
        if username_matches & password_matches:
            matched_identity = principal.identity

    return matched_identity


def authenticate_api_key(
    api_key: str | None,
    *,
    authorization_header_present: bool,
) -> SyntheticIdentity | None:
    if authorization_header_present or not isinstance(api_key, str):
        return None

    matched_identity = None
    for principal in _PRINCIPALS:
        if _matches_secret(api_key, principal.api_key):
            matched_identity = principal.identity

    return matched_identity


def authenticate_bearer(
    authorization: Authorization | None,
    *,
    api_key_present: bool,
) -> SyntheticIdentity | None:
    if (
        api_key_present
        or authorization is None
        or authorization.type.lower() != "bearer"
    ):
        return None

    token = authorization.token
    if not isinstance(token, str):
        return None

    matched_identity = None
    for principal in _PRINCIPALS:
        if _matches_secret(token, principal.bearer_token):
            matched_identity = principal.identity

    return matched_identity


def synthetic_identities() -> tuple[SyntheticIdentity, ...]:
    return tuple(principal.identity for principal in _PRINCIPALS)


def identity_payload(
    identity: SyntheticIdentity,
) -> dict[str, int | str | list[str]]:
    return {
        "id": identity.id,
        "username": identity.username,
        "roles": list(identity.roles),
    }


def _matches_secret(candidate: str, expected: str) -> bool:
    candidate_bytes = candidate.encode(
        "utf-8",
        errors="surrogatepass",
    )
    expected_bytes = expected.encode("utf-8")
    return hmac.compare_digest(candidate_bytes, expected_bytes)
