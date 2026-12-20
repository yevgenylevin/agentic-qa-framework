"""Exercise the structured output boundary with offline model responses."""

from traceback import format_exception
from typing import Literal, assert_type

import pytest
from pydantic import BaseModel, ConfigDict, Field

from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.structured_output import (
    StructuredOutputError,
    parse_structured_response,
)


class Sample(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=1)
    count: int = Field(ge=1, le=5)


class Batch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit: Literal["items", "groups"]
    samples: list[Sample] = Field(min_length=1)
    weight: float = Field(gt=0)


def _response(content: str) -> ModelResponse:
    return ModelResponse(
        provider="offline",
        model="test-model",
        content=content,
        usage=TokenUsage(input_tokens=None, output_tokens=None),
    )


def test_valid_object_returns_typed_model_and_preserves_field_text():
    response = _response(' \r\n{"label": "  First sample  ", "count": 1}\t')

    result = assert_type(parse_structured_response(response, Sample), Sample)

    assert type(result) is Sample
    assert result.label == "  First sample  "
    assert result.count == 1


def test_different_schema_validates_nested_objects_and_finite_numbers():
    response = _response(
        '{"unit": "items", "samples": [{"label": "First", "count": 5}], "weight": 2.5e-1}'
    )

    result = assert_type(parse_structured_response(response, Batch), Batch)

    assert type(result) is Batch
    assert result.unit == "items"
    assert result.samples == [Sample(label="First", count=5)]
    assert result.weight == 0.25


@pytest.mark.parametrize(
    "content",
    [
        pytest.param('{"label": "First"}', id="missing-field"),
        pytest.param('{"label": "First", "count": 1, "extra": true}', id="extra-field"),
        pytest.param('{"label": "First", "count": "1"}', id="numeric-string"),
        pytest.param('{"label": "First", "count": true}', id="boolean-integer"),
        pytest.param('{"label": "First", "count": 1.0}', id="float-integer"),
        pytest.param('{"label": 1, "count": 1}', id="wrong-label-type"),
        pytest.param('{"label": "", "count": 1}', id="empty-label"),
        pytest.param('{"label": "First", "count": 0}', id="below-minimum"),
        pytest.param('{"label": "First", "count": 6}', id="above-maximum"),
    ],
)
def test_schema_violations_are_validation_failures(content):
    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), Sample)

    assert error.value.stage == "validation"


@pytest.mark.parametrize(
    "sample",
    [
        pytest.param('{"label": "First"}', id="nested-missing"),
        pytest.param('{"label": "First", "count": 1, "extra": true}', id="nested-extra"),
        pytest.param('{"label": "First", "count": "1"}', id="nested-invalid-type"),
        pytest.param('{"label": "First", "count": 6}', id="nested-invalid-value"),
    ],
)
def test_nested_schema_violations_are_validation_failures(sample):
    content = f'{{"unit": "items", "samples": [{sample}], "weight": 1.5}}'

    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), Batch)

    assert error.value.stage == "validation"


@pytest.mark.parametrize(
    "content",
    [
        pytest.param('{"label": "First", "count": 1', id="truncated-object"),
        pytest.param('{"label": "First", "count": 1,}', id="trailing-comma"),
        pytest.param('```json\n{"label": "First", "count": 1}\n```', id="markdown"),
        pytest.param('{"label": "First", "count": 1} trailing', id="trailing-text"),
        pytest.param('{"label": "First", "count": 1} {}', id="multiple-objects"),
        pytest.param('[{"label": "First", "count": 1}]', id="array-root"),
        pytest.param('"text"', id="string-root"),
        pytest.param("1", id="number-root"),
        pytest.param("true", id="boolean-root"),
        pytest.param("null", id="null-root"),
        pytest.param('{"label": "First", "count": 1, "count": 1}', id="duplicate-key"),
        pytest.param(
            r'{"label": "First", "count": 1, "\u0063ount": 2}', id="escaped-duplicate"
        ),
        pytest.param(
            '{"items": [{"label": "First", "label": "Second"}]}', id="nested-duplicate"
        ),
    ],
)
def test_invalid_json_objects_are_parsing_failures(content):
    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), Sample)

    assert error.value.stage == "parsing"


@pytest.mark.parametrize("number", ["NaN", "Infinity", "-Infinity", "1e400", "-1e400"])
def test_nonfinite_numbers_are_parsing_failures_even_in_nested_arrays(number):
    content = f'{{"label": "First", "count": 1, "extra": [{number}]}}'

    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), Sample)

    assert error.value.stage == "parsing"


@pytest.mark.parametrize(
    ("content", "stage", "message"),
    [
        (
            '{"private-marker": 1, "private-marker": 2}',
            "parsing",
            "Model response must contain a single valid JSON object.",
        ),
        (
            '{"label": "First", "count": "private-marker", "private-field": true}',
            "validation",
            "Model response does not match the structured output schema.",
        ),
    ],
)
def test_structured_output_errors_do_not_expose_model_content(content, stage, message):
    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), Sample)

    assert error.value.stage == stage
    assert str(error.value) == message
    assert error.value.__cause__ is None
    assert error.value.__context__ is None
    traceback = "".join(format_exception(error.value))
    assert "private-marker" not in traceback
    assert "private-field" not in traceback
