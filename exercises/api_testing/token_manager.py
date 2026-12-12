"""Bounded JWT access-token issuance, validation, and revocation."""

import math
import re
import secrets
import threading
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

import jwt

from exercises.api_testing.server_authentication import SyntheticIdentity
from exercises.file_handling.secret_value import SecretValue


TOKEN_ISSUER = "https://qa-training-api.example.test"
TOKEN_AUDIENCE = "qa-training-api"
DEFAULT_ACCESS_TOKEN_LIFETIME = 300
_TOKEN_ALGORITHM = "HS256"
_REQUIRED_CLAIMS = ("sub", "iss", "aud", "iat", "nbf", "exp", "jti")
_COMPACT_JWT_PATTERN = re.compile(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+){2}")

Clock = Callable[[], int | float]


class TokenManagerConfigurationError(ValueError):
    """Raised when token-manager dependencies are invalid."""


class TokenValidationError(ValueError):
    """Raised when an access token is invalid or revoked."""


@dataclass(frozen=True, slots=True)
class IssuedAccessToken:
    access_token: SecretValue = field(repr=False)
    expires_in: int = DEFAULT_ACCESS_TOKEN_LIFETIME


class TokenManager:
    """Manage signed access tokens using a fixed HS256 policy.

    Access tokens have a fixed 300-second lifetime.

    PyJWT's public decode API has no injected-clock parameter. Signature,
    issuer, audience, and required-claim verification remain enabled; only
    PyJWT's exp, nbf, and iat time checks are disabled so strict temporal
    validation can use the injected clock.
    """

    def __init__(
        self,
        identities: Iterable[SyntheticIdentity],
        *,
        signing_key: bytes | None = None,
        clock: Clock | None = None,
    ) -> None:
        key = secrets.token_bytes(32) if signing_key is None else signing_key
        if not isinstance(key, bytes) or len(key) < 32:
            raise TokenManagerConfigurationError(
                "Signing key must contain at least 32 bytes."
            )
        if clock is not None and not callable(clock):
            raise TokenManagerConfigurationError(
                "Token clock must be callable."
            )

        identity_map: dict[str, SyntheticIdentity] = {}
        for identity in identities:
            if (
                not isinstance(identity, SyntheticIdentity)
                or type(identity.id) is not int
                or identity.id <= 0
                or str(identity.id) in identity_map
            ):
                raise TokenManagerConfigurationError(
                    "Synthetic identity configuration is invalid."
                )
            identity_map[str(identity.id)] = identity
        if not identity_map:
            raise TokenManagerConfigurationError(
                "At least one synthetic identity is required."
            )

        self._signing_key = key
        self._clock = time.time if clock is None else clock
        self._identities = MappingProxyType(identity_map)
        self._revoked_tokens: dict[str, int] = {}
        self._revocation_lock = threading.Lock()

    def __repr__(self) -> str:
        return "TokenManager(signing_key=[REDACTED])"

    def issue_token(self, identity_id: int) -> IssuedAccessToken:
        if type(identity_id) is not int:
            raise TokenManagerConfigurationError(
                "Synthetic identity configuration is invalid."
            )

        identity = self._identities.get(str(identity_id))
        if identity is None:
            raise TokenManagerConfigurationError(
                "Synthetic identity configuration is invalid."
            )

        current_time = self._current_time()
        issued_at = math.floor(current_time)
        claims = {
            "sub": str(identity.id),
            "iss": TOKEN_ISSUER,
            "aud": TOKEN_AUDIENCE,
            "iat": issued_at,
            "nbf": issued_at,
            "exp": issued_at + DEFAULT_ACCESS_TOKEN_LIFETIME,
            "jti": secrets.token_urlsafe(24),
        }

        with self._revocation_lock:
            self._purge_expired_revocations(current_time)

        encoded_token = jwt.encode(
            claims,
            self._signing_key,
            algorithm=_TOKEN_ALGORITHM,
        )
        return IssuedAccessToken(
            access_token=SecretValue(encoded_token),
        )

    def validate_token(self, token: str) -> SyntheticIdentity:
        claims, identity = self._decode_validated_token(token)

        with self._revocation_lock:
            self._validate_active_token_locked(claims)

        return identity

    def revoke_token(self, token: str) -> None:
        claims, _ = self._decode_validated_token(token)

        with self._revocation_lock:
            self._validate_active_token_locked(claims)
            self._revoked_tokens[claims["jti"]] = claims["exp"]

    @property
    def revoked_token_count(self) -> int:
        with self._revocation_lock:
            self._purge_expired_revocations(self._current_time())
            return len(self._revoked_tokens)

    def _validate_active_token_locked(
        self,
        claims: dict[str, Any],
    ) -> None:
        """Validate temporal and revocation state under the lock."""
        current_time = self._current_time()
        self._purge_expired_revocations(current_time)

        issued_at = claims["iat"]
        not_before = claims["nbf"]
        expires_at = claims["exp"]

        if (
            issued_at > current_time
            or not_before > current_time
            or not issued_at <= not_before < expires_at
            or expires_at - issued_at != DEFAULT_ACCESS_TOKEN_LIFETIME
            or current_time >= expires_at
            or claims["jti"] in self._revoked_tokens
        ):
            raise TokenValidationError("Invalid access token.")

    def _decode_validated_token(
        self,
        token: str,
    ) -> tuple[dict[str, Any], SyntheticIdentity]:
        if not isinstance(token, str) or not _COMPACT_JWT_PATTERN.fullmatch(token):
            raise TokenValidationError("Invalid access token.")

        try:
            claims = jwt.decode(
                token,
                self._signing_key,
                algorithms=[_TOKEN_ALGORITHM],
                issuer=TOKEN_ISSUER,
                audience=TOKEN_AUDIENCE,
                options={
                    "require": list(_REQUIRED_CLAIMS),
                    "verify_signature": True,
                    "verify_iss": True,
                    "verify_aud": True,
                    "verify_exp": False,
                    "verify_nbf": False,
                    "verify_iat": False,
                },
            )
        except (jwt.PyJWTError, TypeError, ValueError, OverflowError):
            raise TokenValidationError("Invalid access token.") from None

        if not isinstance(claims, dict):
            raise TokenValidationError("Invalid access token.")

        subject = claims.get("sub")
        issuer = claims.get("iss")
        audience = claims.get("aud")
        issued_at = claims.get("iat")
        not_before = claims.get("nbf")
        expires_at = claims.get("exp")
        token_id = claims.get("jti")
        if (
            not isinstance(subject, str)
            or issuer != TOKEN_ISSUER
            or audience != TOKEN_AUDIENCE
            or type(issued_at) is not int
            or type(not_before) is not int
            or type(expires_at) is not int
            or not isinstance(token_id, str)
            or not token_id.strip()
        ):
            raise TokenValidationError("Invalid access token.")

        identity = self._identities.get(subject)
        if identity is None:
            raise TokenValidationError("Invalid access token.")

        return claims, identity

    def _current_time(self) -> int | float:
        current_time = self._clock()
        if type(current_time) not in (int, float):
            raise TokenManagerConfigurationError(
                "Token clock must return a finite numeric timestamp."
            )
        try:
            finite = math.isfinite(current_time)
        except OverflowError:
            finite = False
        if not finite:
            raise TokenManagerConfigurationError(
                "Token clock must return a finite numeric timestamp."
            )
        return current_time

    def _purge_expired_revocations(
        self,
        current_time: int | float,
    ) -> None:
        expired_ids = [
            token_id
            for token_id, expires_at in self._revoked_tokens.items()
            if expires_at <= current_time
        ]
        for token_id in expired_ids:
            del self._revoked_tokens[token_id]
