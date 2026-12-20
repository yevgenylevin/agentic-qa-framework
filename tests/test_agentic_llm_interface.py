"""Offline tests for the provider-independent text interface."""

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.contracts import ModelRequest, ModelResponse, TokenUsage
from exercises.agentic_qa.provider import LLMProvider

REQUEST_DATA = {
    "instructions": "Summarize the evidence.",
    "input_text": "One check passed.",
    "max_output_tokens": 1,
}
USAGE_DATA = {"input_tokens": 0, "output_tokens": None}
RESPONSE_DATA = {
    "provider": "offline",
    "model": "test-model",
    "content": "The check passed.",
    "usage": USAGE_DATA,
}


def test_valid_request_and_response_preserve_text():
    instructions = "  Summarize the evidence.\n"
    input_text = "Setup:\n\tOne check passed.\n"
    content = "  Result:\n\tPass\n"

    request = ModelRequest(
        instructions=instructions, input_text=input_text, max_output_tokens=1
    )
    response = ModelResponse(
        provider="offline",
        model="test-model",
        content=content,
        usage=TokenUsage(input_tokens=6, output_tokens=1),
    )

    assert request.instructions == instructions
    assert request.input_text == input_text
    assert request.max_output_tokens == 1
    assert response.provider == "offline"
    assert response.model == "test-model"
    assert response.content == content
    assert response.usage.input_tokens == 6
    assert response.usage.output_tokens == 1


@pytest.mark.parametrize(("input_tokens", "output_tokens"), [(0, None), (None, 0)])
def test_zero_and_unknown_usage_remain_distinct(input_tokens, output_tokens):
    response = ModelResponse.model_validate(
        {
            **RESPONSE_DATA,
            "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens},
        }
    )

    assert response.usage.model_dump() == {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


@pytest.mark.parametrize(
    ("contract", "data", "field"),
    [
        (ModelRequest, REQUEST_DATA, "instructions"),
        (ModelRequest, REQUEST_DATA, "input_text"),
        (ModelRequest, REQUEST_DATA, "max_output_tokens"),
        (TokenUsage, USAGE_DATA, "input_tokens"),
        (TokenUsage, USAGE_DATA, "output_tokens"),
        (ModelResponse, RESPONSE_DATA, "provider"),
        (ModelResponse, RESPONSE_DATA, "model"),
        (ModelResponse, RESPONSE_DATA, "content"),
        (ModelResponse, RESPONSE_DATA, "usage"),
    ],
)
def test_missing_required_fields_are_rejected(contract, data, field):
    payload = data.copy()
    del payload[field]

    with pytest.raises(ValidationError) as error:
        contract.model_validate(payload)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        ((field,), "missing")
    ]


@pytest.mark.parametrize("blank", ["", " \t\r\n\u00a0"], ids=["empty", "whitespace"])
@pytest.mark.parametrize(
    ("contract", "data", "field"),
    [
        (ModelRequest, REQUEST_DATA, "instructions"),
        (ModelRequest, REQUEST_DATA, "input_text"),
        (ModelResponse, RESPONSE_DATA, "provider"),
        (ModelResponse, RESPONSE_DATA, "model"),
        (ModelResponse, RESPONSE_DATA, "content"),
    ],
)
def test_blank_text_is_rejected(contract, data, field, blank):
    with pytest.raises(ValidationError) as error:
        contract.model_validate({**data, field: blank})

    assert [item["loc"] for item in error.value.errors()] == [(field,)]


@pytest.mark.parametrize("limit", [0, -1])
def test_nonpositive_output_limits_are_rejected(limit):
    with pytest.raises(ValidationError) as error:
        ModelRequest.model_validate({**REQUEST_DATA, "max_output_tokens": limit})

    assert error.value.errors()[0]["type"] == "greater_than"


@pytest.mark.parametrize("field", ["input_tokens", "output_tokens"])
def test_negative_usage_is_rejected(field):
    with pytest.raises(ValidationError) as error:
        TokenUsage.model_validate({**USAGE_DATA, field: -1})

    assert error.value.errors()[0]["type"] == "greater_than_equal"


@pytest.mark.parametrize("count", [True, False, "1", 1.0])
@pytest.mark.parametrize(
    ("contract", "data", "field"),
    [
        (ModelRequest, REQUEST_DATA, "max_output_tokens"),
        (TokenUsage, USAGE_DATA, "input_tokens"),
        (TokenUsage, USAGE_DATA, "output_tokens"),
    ],
)
def test_token_fields_reject_nonintegers(contract, data, field, count):
    with pytest.raises(ValidationError) as error:
        contract.model_validate({**data, field: count})

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        ((field,), "int_type")
    ]


@pytest.mark.parametrize(
    ("contract", "data", "field", "value"),
    [
        (ModelRequest, REQUEST_DATA, "instructions", b"Summarize."),
        (ModelRequest, REQUEST_DATA, "input_text", 12),
        (ModelRequest, REQUEST_DATA, "max_output_tokens", None),
        (ModelResponse, RESPONSE_DATA, "provider", b"offline"),
        (ModelResponse, RESPONSE_DATA, "model", 12),
        (ModelResponse, RESPONSE_DATA, "content", ["Some text"]),
        (ModelResponse, RESPONSE_DATA, "usage", None),
    ],
)
def test_other_invalid_field_types_are_rejected(contract, data, field, value):
    with pytest.raises(ValidationError) as error:
        contract.model_validate({**data, field: value})

    assert [item["loc"] for item in error.value.errors()] == [(field,)]


@pytest.mark.parametrize(
    ("contract", "data", "location"),
    [
        (ModelRequest, {**REQUEST_DATA, "extra": 1}, ("extra",)),
        (TokenUsage, {**USAGE_DATA, "extra": 1}, ("extra",)),
        (ModelResponse, {**RESPONSE_DATA, "extra": 1}, ("extra",)),
        (
            ModelResponse,
            {**RESPONSE_DATA, "usage": {**USAGE_DATA, "extra": 1}},
            ("usage", "extra"),
        ),
    ],
)
def test_unexpected_fields_are_rejected(contract, data, location):
    with pytest.raises(ValidationError) as error:
        contract.model_validate(data)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        (location, "extra_forbidden")
    ]


def test_contracts_are_immutable_including_nested_usage():
    request = ModelRequest.model_validate(REQUEST_DATA)
    response = ModelResponse.model_validate(RESPONSE_DATA)

    for instance, field, value in [
        (request, "max_output_tokens", 2),
        (response, "content", "Changed text"),
        (response.usage, "input_tokens", 1),
    ]:
        with pytest.raises(ValidationError) as error:
            setattr(instance, field, value)

        assert error.value.errors()[0]["type"] == "frozen_instance"


class EchoProvider:
    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        return ModelResponse(
            provider="echo",
            model="test-echo",
            content=request.input_text,
            usage=TokenUsage(input_tokens=None, output_tokens=None),
        )


class InstructionProvider:
    def complete(self, request: ModelRequest, *, timeout_seconds: float) -> ModelResponse:
        return ModelResponse(
            provider="instruction",
            model="test-instruction",
            content=request.instructions,
            usage=TokenUsage(input_tokens=6, output_tokens=1),
        )


def test_provider_implementations_are_interchangeable():
    def complete_with(provider: LLMProvider, request: ModelRequest) -> ModelResponse:
        return provider.complete(request, timeout_seconds=1.0)

    request = ModelRequest.model_validate(REQUEST_DATA)
    echo_response = complete_with(EchoProvider(), request)
    instruction_response = complete_with(InstructionProvider(), request)

    assert echo_response.provider == "echo"
    assert echo_response.content == request.input_text
    assert instruction_response.provider == "instruction"
    assert instruction_response.content == request.instructions
