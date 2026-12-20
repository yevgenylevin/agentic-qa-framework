"""Interface for interchangeable text model providers."""

from enum import StrEnum
from typing import Protocol

from .contracts import ModelRequest, ModelResponse, TokenUsage


class ProviderFailureKind(StrEnum):
    """Classifications supplied by a provider adapter or the executor."""

    TRANSIENT = "transient"
    TIMEOUT = "timeout"
    RATE_LIMITED = "rate_limited"
    PERMANENT = "permanent"
    REFUSAL = "refusal"
    TRUNCATED = "truncated"
    UNEXPECTED = "unexpected"


class ProviderError(Exception):
    """A classified failure with optional usage and a fixed diagnostic."""

    def __init__(self, kind: ProviderFailureKind, *, usage: TokenUsage | None = None) -> None:
        if not isinstance(kind, ProviderFailureKind):
            raise TypeError("Provider error requires a recognized failure kind.")
        if usage is not None and not isinstance(usage, TokenUsage):
            raise TypeError("Provider error usage must be a TokenUsage instance.")
        self.kind = kind
        self.usage = usage
        super().__init__(f"Model provider failed ({kind.value}).")

    @property
    def retryable(self) -> bool:
        return self.kind in (
            ProviderFailureKind.TRANSIENT,
            ProviderFailureKind.TIMEOUT,
            ProviderFailureKind.RATE_LIMITED,
        )


class LLMProvider(Protocol):
    """Complete a text request through a provider implementation."""

    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        """Return a successful completion or raise a classified provider error."""
        ...
