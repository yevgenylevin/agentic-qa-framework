"""Verify offline validation and argument selection for regression proposals."""

import json

import pytest
from pydantic import ValidationError

from exercises.agentic_qa.contracts import ModelResponse, TokenUsage
from exercises.agentic_qa.structured_output import StructuredOutputError, parse_structured_response
from exercises.agentic_qa.tool_contracts import RegressionToolProposal, pytest_regression_args

VALID_PROPOSAL = {"operation": "pytest_regression", "profile": "sequential"}


def _response(content: str) -> ModelResponse:
    return ModelResponse(
        provider="offline",
        model="test-model",
        content=content,
        usage=TokenUsage(input_tokens=None, output_tokens=None),
    )


@pytest.mark.parametrize(
    ("profile", "expected_args"),
    [
        ("sequential", ("-m", "pytest", "-q", "-n", "0")),
        ("parallel_2", ("-m", "pytest", "-q", "-n", "2", "--dist", "load")),
    ],
)
def test_structured_proposal_selects_the_exact_pytest_arguments(profile, expected_args):
    payload = {"operation": "pytest_regression", "profile": profile}

    proposal = parse_structured_response(_response(json.dumps(payload)), RegressionToolProposal)

    assert proposal == RegressionToolProposal.model_validate(payload)
    assert pytest_regression_args(proposal) == expected_args


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("operation", "pytest"),
        ("operation", ""),
        ("operation", None),
        ("operation", ["pytest_regression"]),
        ("profile", "parallel"),
        ("profile", "Sequential"),
        ("profile", "sequential "),
        ("profile", 2),
        ("profile", True),
        ("profile", {"name": "parallel_2"}),
    ],
)
def test_unknown_and_malformed_values_are_rejected(field, value):
    with pytest.raises(ValidationError) as error:
        RegressionToolProposal.model_validate({**VALID_PROPOSAL, field: value})

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        ((field,), "literal_error")
    ]


@pytest.mark.parametrize("field", ["operation", "profile"])
def test_proposal_requires_both_fields(field):
    payload = VALID_PROPOSAL.copy()
    del payload[field]

    with pytest.raises(ValidationError) as error:
        RegressionToolProposal.model_validate(payload)

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [((field,), "missing")]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("args", ["-k", "specific_test"]),
        ("command", "noop"),
        ("test_path", "tests/example.py"),
        ("workers", 4),
        ("env", {"PYTEST_ADDOPTS": "-x"}),
        ("timeout_seconds", 30),
        ("approved", True),
        ("approval_id", "untrusted-reference"),
    ],
)
def test_proposal_rejects_extra_fields(field, value):
    with pytest.raises(ValidationError) as error:
        RegressionToolProposal.model_validate({**VALID_PROPOSAL, field: value})

    assert [(item["loc"], item["type"]) for item in error.value.errors()] == [
        ((field,), "extra_forbidden")
    ]


@pytest.mark.parametrize(("field", "value"), [("operation", "other"), ("profile", "parallel_2")])
def test_proposal_is_immutable(field, value):
    proposal = RegressionToolProposal(operation="pytest_regression", profile="sequential")

    with pytest.raises(ValidationError) as error:
        setattr(proposal, field, value)

    assert error.value.errors()[0]["type"] == "frozen_instance"
    assert proposal.model_dump() == VALID_PROPOSAL


@pytest.mark.parametrize(
    ("content", "stage"),
    [
        ('{"operation": "pytest_regression", "profile": "sequential", "args": ["-x"]}', "validation"),
        ('{"operation": "pytest_regression", "profile": "sequential", "approved": true}', "validation"),
        ('{"operation": "pytest_regression", "profile": 2}', "validation"),
        ('{"operation": "pytest_regression", "profile": "sequential", "profile": "parallel_2"}', "parsing"),
    ],
)
def test_structured_output_rejects_invalid_tool_proposals(content, stage):
    with pytest.raises(StructuredOutputError) as error:
        parse_structured_response(_response(content), RegressionToolProposal)

    assert error.value.stage == stage
