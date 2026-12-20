"""Interface for interchangeable text model providers."""

from typing import Protocol

from .contracts import ModelRequest, ModelResponse


class LLMProvider(Protocol):
    """Complete a text request through a provider implementation."""

    def complete(self, request: ModelRequest) -> ModelResponse:
        """Return the successful textual completion for the request."""
        ...
