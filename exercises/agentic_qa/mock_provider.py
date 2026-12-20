"""A deterministic, offline implementation of the text provider protocol."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Annotated

from pydantic import Field, TypeAdapter, ValidationError

from .contracts import ModelRequest, ModelResponse, TokenUsage, _Contract
from .provider import ProviderError, ProviderFailureKind

_TIMEOUT = TypeAdapter(Annotated[float, Field(strict=True, gt=0, allow_inf_nan=False)])


class MockFailure(_Contract):
    """A scripted failure with an explicit synthetic usage report or None."""

    kind: ProviderFailureKind
    usage: TokenUsage | None


class MockScenarioExhausted(ProviderError):
    """A permanent failure for a call made after the script is consumed."""

    def __init__(self) -> None:
        super().__init__(
            ProviderFailureKind.PERMANENT,
            usage=TokenUsage(input_tokens=0, output_tokens=0),
        )


@dataclass(frozen=True, slots=True)
class MockInvocation:
    """Call metadata that excludes all request text."""

    timeout_seconds: float
    max_output_tokens: int


class MockProvider:
    """Consume one immutable scripted step per call with a valid timeout."""

    def __init__(self, scenario: Sequence[ModelResponse | MockFailure]) -> None:
        self._scenario = tuple(scenario)
        if not all(isinstance(step, (ModelResponse, MockFailure)) for step in self._scenario):
            raise TypeError("Mock scenario steps must be model responses or mock failures.")
        self._invocations: list[MockInvocation] = []

    @property
    def invocation_count(self) -> int:
        """Count calls with valid timeouts, including calls after exhaustion."""
        return len(self._invocations)

    @property
    def invocations(self) -> tuple[MockInvocation, ...]:
        return tuple(self._invocations)

    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        try:
            timeout = _TIMEOUT.validate_python(timeout_seconds)
        except ValidationError:
            raise ValueError("Mock provider timeout must be a finite positive number.") from None

        step_index = self.invocation_count
        self._invocations.append(MockInvocation(timeout, request.max_output_tokens))
        if step_index >= len(self._scenario):
            raise MockScenarioExhausted()

        step = self._scenario[step_index]
        if isinstance(step, MockFailure):
            raise ProviderError(step.kind, usage=step.usage)
        return step
