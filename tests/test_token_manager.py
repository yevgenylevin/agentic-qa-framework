from concurrent.futures import ThreadPoolExecutor

import jwt
import pytest

from exercises.api_testing.server_authentication import synthetic_identities
from exercises.api_testing.token_manager import (
    IssuedAccessToken,
    TokenManager,
    TokenManagerConfigurationError,
    TokenValidationError,
)


EXPECTED_TOKEN_LIFETIME = 300
EXPECTED_TOKEN_AUDIENCE = "qa-training-api"
EXPECTED_TOKEN_ISSUER = "https://qa-training-api.example.test"


SIGNING_KEY = b"synthetic-token-signing-key-for-focused-tests"
OTHER_SIGNING_KEY = b"different-synthetic-token-signing-key-value"
INITIAL_TIME = 1_700_000_000
REQUIRED_CLAIMS = {
    "sub",
    "iss",
    "aud",
    "iat",
    "nbf",
    "exp",
    "jti",
}


class MutableClock:
    def __init__(self, value: int | float = INITIAL_TIME) -> None:
        self.value = value

    def __call__(self) -> int | float:
        return self.value


@pytest.fixture
def clock():
    return MutableClock()


@pytest.fixture
def manager(clock):
    return TokenManager(
        synthetic_identities(),
        signing_key=SIGNING_KEY,
        clock=clock,
    )


def _valid_claims(**overrides):
    claims = {
        "sub": "101",
        "iss": EXPECTED_TOKEN_ISSUER,
        "aud": EXPECTED_TOKEN_AUDIENCE,
        "iat": INITIAL_TIME,
        "nbf": INITIAL_TIME,
        "exp": INITIAL_TIME + EXPECTED_TOKEN_LIFETIME,
        "jti": "synthetic-test-token-id",
    }
    claims.update(overrides)
    return claims


def _signed_token(
    *,
    claims=None,
    signing_key=SIGNING_KEY,
    algorithm="HS256",
):
    return jwt.encode(
        _valid_claims() if claims is None else claims,
        signing_key,
        algorithm=algorithm,
    )


def _issued_value(issued: IssuedAccessToken) -> str:
    return issued.access_token.reveal()


def test_issues_signed_tokens_with_required_claims_and_unique_ids(manager):
    first = manager.issue_token(101)
    second = manager.issue_token(101)
    first_token = _issued_value(first)
    second_token = _issued_value(second)

    first_claims = jwt.decode(
        first_token,
        SIGNING_KEY,
        algorithms=["HS256"],
        issuer=EXPECTED_TOKEN_ISSUER,
        audience=EXPECTED_TOKEN_AUDIENCE,
        options={
            "verify_exp": False,
            "verify_nbf": False,
            "verify_iat": False,
        },
    )
    second_claims = jwt.decode(
        second_token,
        SIGNING_KEY,
        algorithms=["HS256"],
        issuer=EXPECTED_TOKEN_ISSUER,
        audience=EXPECTED_TOKEN_AUDIENCE,
        options={
            "verify_exp": False,
            "verify_nbf": False,
            "verify_iat": False,
        },
    )

    assert set(first_claims) == REQUIRED_CLAIMS
    assert first_claims["sub"] == "101"
    assert first_claims["iat"] == INITIAL_TIME
    assert first_claims["nbf"] == INITIAL_TIME
    assert first_claims["exp"] == (
        INITIAL_TIME + EXPECTED_TOKEN_LIFETIME
    )
    assert first_claims["jti"]
    assert first_claims["jti"] != second_claims["jti"]
    assert first.expires_in == EXPECTED_TOKEN_LIFETIME
    assert manager.validate_token(first_token).id == 101


@pytest.mark.parametrize("missing_claim", sorted(REQUIRED_CLAIMS))
def test_rejects_missing_required_claims(manager, missing_claim):
    claims = _valid_claims()
    del claims[missing_claim]

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(_signed_token(claims=claims))


@pytest.mark.parametrize(
    ("claim", "value"),
    [
        ("sub", 101),
        ("aud", [EXPECTED_TOKEN_AUDIENCE]),
        ("iat", True),
        ("nbf", False),
        ("exp", True),
        ("jti", ""),
        ("jti", "   "),
    ],
)
def test_rejects_malformed_claim_types(manager, claim, value):
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(
            _signed_token(claims=_valid_claims(**{claim: value}))
        )


@pytest.mark.parametrize(
    ("claim", "value"),
    [
        ("iss", "https://untrusted.example.test"),
        ("aud", "another-api"),
    ],
)
def test_rejects_untrusted_issuer_and_audience(manager, claim, value):
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(
            _signed_token(claims=_valid_claims(**{claim: value}))
        )


def test_rejects_tokens_at_the_exact_expiration_boundary(manager, clock):
    token = _issued_value(manager.issue_token(101))
    clock.value += EXPECTED_TOKEN_LIFETIME

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(token)


def test_rejects_tokens_before_not_before(manager):
    claims = _valid_claims(nbf=INITIAL_TIME + 1)

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(_signed_token(claims=claims))


def test_rejects_future_issuance_timestamp(manager):
    claims = _valid_claims(
        iat=INITIAL_TIME + 1,
        nbf=INITIAL_TIME + 1,
        exp=INITIAL_TIME + 1 + EXPECTED_TOKEN_LIFETIME,
    )

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(_signed_token(claims=claims))


@pytest.mark.parametrize(
    "claims",
    [
        _valid_claims(nbf=INITIAL_TIME - 1),
        _valid_claims(exp=INITIAL_TIME + 1),
        _valid_claims(exp=INITIAL_TIME + EXPECTED_TOKEN_LIFETIME - 1),
    ],
)
def test_rejects_inconsistent_temporal_claims(manager, claims):
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(_signed_token(claims=claims))


def test_rejects_unknown_identities(manager):
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(
            _signed_token(claims=_valid_claims(sub="999"))
        )


def test_rejects_invalid_signatures_and_different_signing_keys(manager):
    wrong_key_token = _signed_token(signing_key=OTHER_SIGNING_KEY)
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(wrong_key_token)


@pytest.mark.parametrize("algorithm", ["HS384", "none"])
def test_rejects_unsupported_and_unsigned_algorithms(manager, algorithm):
    key = (
        ""
        if algorithm == "none"
        else b"synthetic-test-signing-key-with-at-least-48-bytes"
    )
    token = _signed_token(algorithm=algorithm, signing_key=key)

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(token)


@pytest.mark.parametrize("token", ["", "not-a-jwt", "a.b.c", "a.b"])
def test_rejects_malformed_token_formats(manager, token):
    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(token)


def test_revocation_is_token_specific_and_expires(clock, manager):
    first = _issued_value(manager.issue_token(101))
    second = _issued_value(manager.issue_token(101))

    manager.revoke_token(first)

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        manager.validate_token(first)
    assert manager.validate_token(second).id == 101
    assert manager.revoked_token_count == 1

    clock.value += EXPECTED_TOKEN_LIFETIME
    assert manager.revoked_token_count == 0


def test_concurrent_revocations_are_thread_safe(manager):
    tokens = [
        _issued_value(manager.issue_token(101))
        for _ in range(12)
    ]

    with ThreadPoolExecutor(max_workers=4) as executor:
        list(executor.map(manager.revoke_token, tokens))

    assert manager.revoked_token_count == len(tokens)


def test_revocation_state_is_instance_local(clock):
    first = TokenManager(
        synthetic_identities(),
        signing_key=SIGNING_KEY,
        clock=clock,
    )
    second = TokenManager(
        synthetic_identities(),
        signing_key=SIGNING_KEY,
        clock=clock,
    )
    token = _issued_value(first.issue_token(101))

    first.revoke_token(token)

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        first.validate_token(token)
    assert second.validate_token(token).id == 101


def test_default_signing_keys_are_isolated(clock):
    first = TokenManager(synthetic_identities(), clock=clock)
    second = TokenManager(synthetic_identities(), clock=clock)
    token = _issued_value(first.issue_token(101))

    with pytest.raises(TokenValidationError, match="Invalid access token"):
        second.validate_token(token)


def test_secret_material_is_redacted_from_representations_and_errors(manager):
    issued = manager.issue_token(101)
    token = _issued_value(issued)

    assert token not in repr(issued)
    assert token not in repr(issued.access_token)
    assert SIGNING_KEY.decode("ascii") not in repr(manager)

    with pytest.raises(TokenValidationError) as error:
        manager.validate_token("invalid-token")
    assert "invalid-token" not in str(error.value)


@pytest.mark.parametrize(
    "signing_key",
    [b"too-short", "synthetic-string-key-that-is-long-enough"],
)
def test_rejects_invalid_signing_key_configuration(signing_key):
    with pytest.raises(TokenManagerConfigurationError):
        TokenManager(
            synthetic_identities(),
            signing_key=signing_key,
        )


def test_validation_rechecks_expiration_after_revocation_cleanup(
    manager,
    clock,
    monkeypatch,
):
    token = _issued_value(manager.issue_token(101))
    manager.revoke_token(token)

    original_lock = manager._revocation_lock

    class ExpiringLock:
        def __enter__(self):
            original_lock.acquire()
            clock.value = INITIAL_TIME + 300
            manager._purge_expired_revocations(clock.value)

        def __exit__(self, *args):
            original_lock.release()

    monkeypatch.setattr(
        manager,
        "_revocation_lock",
        ExpiringLock(),
    )

    with pytest.raises(TokenValidationError):
        manager.validate_token(token)


def test_token_is_valid_immediately_before_expiration(manager, clock):
    token = _issued_value(manager.issue_token(101))
    clock.value = INITIAL_TIME + EXPECTED_TOKEN_LIFETIME - 0.001

    assert manager.validate_token(token).id == 101


def test_token_is_valid_at_exact_not_before_boundary(manager, clock):
    claims = _valid_claims(nbf=INITIAL_TIME + 10)
    token = _signed_token(claims=claims)

    clock.value = INITIAL_TIME + 10

    assert manager.validate_token(token).id == 101
