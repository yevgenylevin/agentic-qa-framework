"""Validated data exchanged with a text model provider."""

from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


def _require_nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("Text must contain a non-whitespace character")
    return value


_NonblankText = Annotated[str, AfterValidator(_require_nonblank)]
_NonnegativeTokenCount = Annotated[int, Field(ge=0)]


class _Contract(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")


class ModelRequest(_Contract):
    """Instructions, input text and the requested maximum output length."""

    instructions: _NonblankText
    input_text: _NonblankText
    max_output_tokens: Annotated[int, Field(gt=0)]


class TokenUsage(_Contract):
    """Reported token counts, with None for each unknown count."""

    input_tokens: _NonnegativeTokenCount | None
    output_tokens: _NonnegativeTokenCount | None


class ModelResponse(_Contract):
    """A successful textual completion and its reported usage."""

    provider: _NonblankText
    model: _NonblankText
    content: _NonblankText
    usage: TokenUsage
