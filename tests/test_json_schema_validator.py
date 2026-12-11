import copy
import socket
from dataclasses import FrozenInstanceError

import pytest

from exercises.api_testing.json_schema_validator import (
    JsonSchemaValidator,
    SchemaConfigurationError,
    SchemaValidationError,
    SchemaViolation,
)


def test_public_types_are_exposed():
    assert issubclass(SchemaConfigurationError, ValueError)
    assert issubclass(SchemaValidationError, AssertionError)
    assert JsonSchemaValidator({"type": "object"})


def test_schema_violation_is_frozen():
    violation = SchemaViolation(("name",), "minLength", "too short")

    with pytest.raises(FrozenInstanceError):
        violation.message = "changed"


@pytest.mark.parametrize(
    "schema,payload",
    [
        ({"type": "object", "required": ["id"]}, {"id": 1}),
        ({"type": "array", "items": {"type": "integer"}}, [1, 2, 3]),
        ({"type": "string"}, "item"),
        ({"type": "integer"}, 42),
        ({"type": "number"}, 4.5),
        ({"type": "boolean"}, True),
        ({"type": "null"}, None),
    ],
)
def test_valid_objects_arrays_and_scalars(schema, payload):
    assert JsonSchemaValidator(schema).validate(payload) == ()


@pytest.mark.parametrize(
    "schema,payload,expected_path,expected_keyword",
    [
        ({"type": "object", "required": ["id"]}, {}, (), "required"),
        ({"type": "array", "items": {"type": "integer"}}, [1, "bad"], (1,), "type"),
        ({"type": "string", "minLength": 3}, "x", (), "minLength"),
        ({"type": "integer"}, True, (), "type"),
        ({"type": "number"}, "4.5", (), "type"),
        ({"type": "boolean"}, 1, (), "type"),
        ({"type": "null"}, "none", (), "type"),
    ],
)
def test_invalid_objects_arrays_and_scalars(
    schema,
    payload,
    expected_path,
    expected_keyword,
):
    violations = JsonSchemaValidator(schema).validate(payload)

    assert isinstance(violations, tuple)
    assert len(violations) == 1
    assert isinstance(violations[0], SchemaViolation)
    assert violations[0].path == expected_path
    assert violations[0].keyword == expected_keyword
    assert isinstance(violations[0].message, str)


@pytest.mark.parametrize("payload", [None, 0, "anything", [], {}])
def test_boolean_true_schema_accepts_every_payload(payload):
    assert JsonSchemaValidator(True).validate(payload) == ()


@pytest.mark.parametrize("payload", [None, 0, "anything", [], {}])
def test_boolean_false_schema_rejects_every_payload(payload):
    violations = JsonSchemaValidator(False).validate(payload)

    assert len(violations) == 1
    assert violations[0].path == ()
    assert isinstance(violations[0].keyword, (str, type(None)))
    assert isinstance(violations[0].message, str)


@pytest.mark.parametrize(
    "schema",
    [
        None,
        [],
        "object",
        1,
        1.5,
    ],
)
def test_rejects_non_dictionary_and_non_boolean_roots(schema):
    with pytest.raises(SchemaConfigurationError):
        JsonSchemaValidator(schema)


@pytest.mark.parametrize(
    "schema",
    [
        {"type": "not-a-json-schema-type"},
        {"required": "id"},
        {"properties": []},
        {"minimum": "one"},
        {"minLength": -1},
        {"items": 42},
    ],
)
def test_rejects_malformed_schema_definitions(schema):
    with pytest.raises(SchemaConfigurationError):
        JsonSchemaValidator(schema)


@pytest.mark.parametrize(
    "schema",
    [
        "http://json-schema.org/draft-07/schema",
        "https://json-schema.org/draft/2019-09/schema",
        "https://example.com/custom-schema",
    ],
)
def test_rejects_unsupported_root_draft_declarations(schema):
    with pytest.raises(SchemaConfigurationError):
        JsonSchemaValidator({"$schema": schema, "type": "object"})


def test_accepts_supported_root_draft_and_absent_schema():
    JsonSchemaValidator(
        {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
        }
    )
    JsonSchemaValidator({"type": "object"})


def test_returns_all_top_level_violations():
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "name": {"type": "string", "minLength": 2},
            },
            "required": ["id", "name"],
        }
    )

    violations = validator.validate({"id": "one", "name": "x"})

    assert len(violations) == 2
    assert {violation.path for violation in violations} == {("id",), ("name",)}
    assert all(isinstance(violation.keyword, str) for violation in violations)


def test_preserves_nested_object_and_array_paths():
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "minLength": 3},
                        },
                        "required": ["name"],
                    },
                }
            },
            "required": ["items"],
        }
    )

    violations = validator.validate(
        {"items": [{"name": "OK"}, {"name": 42}]}
    )

    assert {violation.path for violation in violations} == {
        ("items", 0, "name"),
        ("items", 1, "name"),
    }
    assert all(isinstance(violation.path[-1], (str, int)) for violation in violations)


def test_nested_required_field_path_is_preserved():
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "children": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["name"],
                    },
                }
            },
        }
    )

    violations = validator.validate({"children": [{}]})

    assert len(violations) == 1
    assert violations[0].path == ("children", 0)
    assert violations[0].keyword == "required"


def test_violation_order_is_deterministic_across_repeated_calls():
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "first": {"type": "integer"},
                "second": {"type": "integer"},
                "third": {"type": "integer"},
            },
        }
    )
    payload = {"third": "x", "first": "x", "second": "x"}

    first = validator.validate(payload)
    second = validator.validate(payload)

    assert len(first) == 3
    assert len(second) == 3

    assert tuple(
        (violation.path, violation.keyword, violation.message)
        for violation in first
    ) == tuple(
        (violation.path, violation.keyword, violation.message)
        for violation in second
    )


def test_assert_valid_returns_none_for_valid_payload():
    validator = JsonSchemaValidator(
        {"type": "object", "properties": {"id": {"type": "integer"}}}
    )

    assert validator.assert_valid({"id": 1}) is None


def test_assert_valid_raises_validation_error_with_violations():
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "id": {"type": "integer"},
                "name": {"type": "string"},
            },
        }
    )

    with pytest.raises(SchemaValidationError) as exc_info:
        validator.assert_valid({"id": "1", "name": 2})

    assert isinstance(exc_info.value.violations, tuple)
    assert len(exc_info.value.violations) == 2
    assert all(
        isinstance(violation, SchemaViolation)
        for violation in exc_info.value.violations
    )


def test_validator_can_be_reused_after_success_and_failure():
    validator = JsonSchemaValidator(
        {"type": "object", "required": ["id"], "properties": {"id": {"type": "integer"}}}
    )

    assert validator.validate({"id": 1}) == ()
    assert len(validator.validate({"id": "bad"})) == 1
    assert validator.validate({"id": 2}) == ()
    assert len(validator.validate({})) == 1


def test_constructor_copies_schema_for_mutation_isolation():
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
        },
        "required": ["name"],
    }
    original = copy.deepcopy(schema)
    validator = JsonSchemaValidator(schema)
    assert schema == original

    schema["properties"]["name"]["type"] = "integer"
    schema["required"].clear()

    assert validator.validate({"name": "Keyboard"}) == ()
    assert len(validator.validate({"name": 42})) == 1
    assert len(validator.validate({})) == 1


def test_validate_does_not_mutate_payload():
    payload = {
        "items": [
            {"name": "Keyboard", "quantity": 2},
        ]
    }
    original = copy.deepcopy(payload)
    validator = JsonSchemaValidator(
        {
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {"type": "object"},
                }
            },
        }
    )

    validator.validate(payload)

    assert payload == original


def test_subsequent_payload_mutation_does_not_change_validation_result():
    payload = {"name": "Keyboard"}
    validator = JsonSchemaValidator(
        {"type": "object", "properties": {"name": {"type": "string"}}}
    )

    assert validator.validate(payload) == ()
    payload["name"] = 42
    assert len(validator.validate({"name": "Mouse"})) == 0
    assert len(validator.validate(payload)) == 1


def test_local_ref_reference_is_supported():
    validator = JsonSchemaValidator(
        {
            "$defs": {
                "identifier": {
                    "type": "integer",
                    "minimum": 1,
                }
            },
            "type": "object",
            "properties": {
                "id": {"$ref": "#/$defs/identifier"},
            },
        }
    )

    assert validator.validate({"id": 1}) == ()
    violations = validator.validate({"id": 0})
    assert len(violations) == 1
    assert violations[0].path == ("id",)


@pytest.mark.parametrize(
    "schema",
    [
        {"$ref": "#/$defs/missing"},
        {
            "$defs": {
                "identifier": {"type": "integer"},
            },
            "$ref": "#/$defs/not_present",
        },
    ],
)
def test_unresolved_local_refs_raise_configuration_error(schema):
    validator = JsonSchemaValidator(schema)

    with pytest.raises(SchemaConfigurationError):
        validator.validate({})


@pytest.mark.parametrize(
    "reference",
    [
        "https://example.com/schema.json",
        "http://example.com/schema.json",
    ],
)
def test_remote_refs_are_not_retrieved(reference, monkeypatch):
    def reject_network(*args, **kwargs):
        pytest.fail("Unexpected network access")

    monkeypatch.setattr(socket, "getaddrinfo", reject_network)
    monkeypatch.setattr(socket.socket, "connect", reject_network)

    validator = JsonSchemaValidator({"$ref": reference})

    with pytest.raises(SchemaConfigurationError):
        validator.validate({})


def test_literal_ref_inside_const_is_not_resolved():
    payload = {"$ref": "https://example.com/data.json"}
    validator = JsonSchemaValidator({"const": payload})

    assert validator.validate(payload) == ()
    assert len(validator.validate({})) == 1


def test_literal_ref_inside_examples_is_not_resolved():
    validator = JsonSchemaValidator({
        "type": "object",
        "examples": [
            {"$ref": "https://example.com/data.json"},
        ],
    })

    assert validator.validate({}) == ()


def test_unused_unresolved_reference_does_not_fail():
    validator = JsonSchemaValidator({
        "type": "object",
        "properties": {
            "optional": {"$ref": "#/$defs/missing"},
        },
    })

    assert validator.validate({}) == ()


def test_encountered_nested_reference_raises_configuration_error():
    validator = JsonSchemaValidator({
        "type": "object",
        "properties": {
            "optional": {"$ref": "#/$defs/missing"},
        },
    })

    with pytest.raises(SchemaConfigurationError):
        validator.validate({"optional": 1})
