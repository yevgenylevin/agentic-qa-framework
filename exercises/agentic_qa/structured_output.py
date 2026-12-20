"""Validate untrusted model text against an application-owned schema."""

from typing import Literal

from pydantic import BaseModel, ValidationError

from exercises.structured_data.json_strict_parsing import parse_json_strict

from .contracts import ModelResponse


class StructuredOutputError(ValueError):
    """Report the failed stage without exposing model content."""

    def __init__(self, stage: Literal["parsing", "validation"]) -> None:
        self.stage = stage
        messages = {
            "parsing": "Model response must contain a single valid JSON object.",
            "validation": "Model response does not match the structured output schema.",
        }
        super().__init__(messages[stage])


def parse_structured_response[OutputModel: BaseModel](
    response: ModelResponse, schema: type[OutputModel]
) -> OutputModel:
    """Decode the entire response and validate its object with strict Python types."""
    try:
        payload = parse_json_strict(response.content)
    except (ValueError, RecursionError):
        payload = None

    if not isinstance(payload, dict):
        raise StructuredOutputError("parsing")

    try:
        return schema.model_validate(payload, strict=True)
    except ValidationError:
        pass

    # Raise outside the handler so the original error is not attached.
    raise StructuredOutputError("validation")
