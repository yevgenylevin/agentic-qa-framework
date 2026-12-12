import copy
from dataclasses import FrozenInstanceError

import pytest

from exercises.api_testing.json_schema_validator import (
    SchemaValidationError,
)
from exercises.api_testing.semantic_validator import (
    ItemSemanticValidator,
    SemanticConfigurationError,
    SemanticValidationError,
    SemanticViolation,
)


@pytest.fixture
def item():
    return {
        "id": 1,
        "name": "Keyboard",
        "quantity": 5,
        "status": "active",
    }


@pytest.fixture
def validator():
    return ItemSemanticValidator()


def test_public_exception_types():
    assert issubclass(SemanticConfigurationError, ValueError)
    assert issubclass(SemanticValidationError, AssertionError)


def test_violation_is_immutable():
    violation = SemanticViolation(
        ("name",), "non_blank", "Invalid name"
    )

    with pytest.raises(FrozenInstanceError):
        violation.message = "changed"


@pytest.mark.parametrize(
    "changes,expected_id",
    [
        ({}, None),
        ({}, 1),
        ({"quantity": 0}, 1),
        ({"status": "reserved", "name": " Keyboard "}, None),
    ],
)
def test_valid_item(validator, item, changes, expected_id):
    payload = {**item, **changes}

    assert validator.validate(
        payload, expected_id=expected_id
    ) == ()


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", 1.0),
        ("quantity", 5.0),
    ],
)
def test_strict_integer(validator, item, field, value):
    violations = validator.validate({**item, field: value})

    assert isinstance(violations, tuple)
    assert len(violations) == 1
    assert violations[0].path == (field,)
    assert violations[0].code == "strict_integer"


@pytest.mark.parametrize("field", ["name", "status"])
@pytest.mark.parametrize("value", ["   ", "\t\n", "\u00a0"])
def test_non_blank_string(validator, item, field, value):
    violations = validator.validate({**item, field: value})

    assert len(violations) == 1
    assert violations[0].path == (field,)
    assert violations[0].code == "non_blank"


def test_multiple_violations_in_fixed_order(validator):
    payload = {
        "id": 1.0,
        "quantity": 5.0,
        "name": " ",
        "status": "\t",
    }

    first = validator.validate(payload, expected_id=2)
    second = validator.validate(payload, expected_id=2)

    assert first == second

    assert [(v.path, v.code) for v in first] == [
        (("id",), "strict_integer"),
        (("quantity",), "strict_integer"),
        (("name",), "non_blank"),
        (("status",), "non_blank"),
    ]


def test_resource_id_mismatch(validator, item):
    violations = validator.validate(item, expected_id=2)

    assert len(violations) == 1
    assert violations[0].path == ("id",)
    assert violations[0].code == "id_mismatch"


@pytest.mark.parametrize(
    "expected_id",
    [0, -1, True, False, 1.0, "1", []],
)
def test_invalid_expected_id(validator, item, expected_id):
    with pytest.raises(SemanticConfigurationError):
        validator.validate(item, expected_id=expected_id)


@pytest.mark.parametrize(
    "payload",
    [
        None,
        [],
        {},
        {"id": 1, "name": "Keyboard", "quantity": 5},
        {
            "id": 1, "name": "Keyboard", "quantity": -1,
            "status": "active",
        },
        {
            "id": 1, "name": "Keyboard", "quantity": True,
            "status": "active",
        },
        {
            "id": 1, "name": "", "quantity": 5,
            "status": "active",
        },
        {
            "id": 0, "name": "Keyboard", "quantity": 5,
            "status": "active",
        },
    ],
)
def test_structural_validation_prerequisite(validator, payload):
    with pytest.raises(SchemaValidationError):
        validator.validate(payload)


def test_configuration_error_takes_precedence(validator):
    with pytest.raises(SemanticConfigurationError):
        validator.validate(None, expected_id=0)


def test_assert_valid_success(validator, item):
    assert validator.assert_valid(item, expected_id=1) is None


def test_assert_valid_failure(validator, item):
    payload = {**item, "name": " "}

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_valid(payload)

    assert exc_info.value.violations == validator.validate(payload)


def test_reuse_and_payload_mutation_isolation(validator, item):
    original = copy.deepcopy(item)

    assert validator.validate(item) == ()

    invalid = {**item, "quantity": 5.0}
    assert len(validator.validate(invalid)) == 1

    assert validator.validate(item) == ()
    assert item == original
    assert invalid["quantity"] == 5.0
    assert type(invalid["quantity"]) is float


def test_semantic_diagnostics_omit_raw_values(validator, item):
    payload = {**item, "id": 987654321}

    violations = validator.validate(
        payload, expected_id=123456789
    )

    assert len(violations) == 1
    assert violations[0].message
    assert "987654321" not in violations[0].message
    assert "123456789" not in violations[0].message


def test_matching_expected_fields(validator, item):
    assert validator.validate(
        item,
        expected_id=1,
        expected_fields={
            "name": "Keyboard",
            "quantity": 5,
            "status": "active",
        },
    ) == ()


@pytest.mark.parametrize(
    "field,value",
    [
        ("name", "Mouse"),
        ("quantity", 10),
        ("status", "reserved"),
    ],
)
def test_expected_field_mismatch(validator, item, field, value):
    violations = validator.validate(
        item,
        expected_fields={field: value},
    )

    assert len(violations) == 1
    assert violations[0].path == (field,)
    assert violations[0].code == "field_mismatch"


def test_multiple_field_mismatches(validator, item):
    violations = validator.validate(
        item,
        expected_id=2,
        expected_fields={
            "status": "reserved",
            "quantity": 10,
            "name": "Mouse",
        },
    )

    assert [(v.path, v.code) for v in violations] == [
        (("id",), "id_mismatch"),
        (("name",), "field_mismatch"),
        (("quantity",), "field_mismatch"),
        (("status",), "field_mismatch"),
    ]


@pytest.mark.parametrize(
    "expected_fields",
    [
        [],
        "quantity",
        42,
        {"id": 1},
        {"unknown": "value"},
        {"quantity": -1},
        {"quantity": True},
        {"quantity": 5.0},
        {"quantity": "5"},
        {"name": ""},
        {"name": "   "},
        {"name": 42},
        {"status": None},
        {"status": "\t"},
    ],
)
def test_invalid_expected_fields(
    validator, item, expected_fields
):
    with pytest.raises(SemanticConfigurationError):
        validator.validate(
            item,
            expected_fields=expected_fields,
        )


@pytest.mark.parametrize("expected_fields", [None, {}])
def test_no_contextual_field_expectations(
    validator, item, expected_fields
):
    assert validator.validate(
        item,
        expected_fields=expected_fields,
    ) == ()


def test_expected_fields_configuration_precedence(validator):
    with pytest.raises(SemanticConfigurationError):
        validator.validate(
            None,
            expected_fields={"unknown": 1},
        )


def test_skip_redundant_field_mismatch(validator, item):
    violations = validator.validate(
        {**item, "quantity": 5.0, "name": " "},
        expected_fields={
            "quantity": 10,
            "name": "Keyboard",
            "status": "reserved",
        },
    )

    assert [(v.path, v.code) for v in violations] == [
        (("quantity",), "strict_integer"),
        (("name",), "non_blank"),
        (("status",), "field_mismatch"),
    ]


def test_assert_valid_with_expected_fields(validator, item):
    assert validator.assert_valid(
        item,
        expected_fields={"quantity": 5},
    ) is None

    with pytest.raises(SemanticValidationError) as exc_info:
        validator.assert_valid(
            item,
            expected_fields={"quantity": 10},
        )

    assert exc_info.value.violations[0].code == "field_mismatch"


def test_expected_fields_are_not_mutated(validator, item):
    expectations = {"quantity": 10, "status": "reserved"}
    original = copy.deepcopy(expectations)

    validator.validate(
        item,
        expected_fields=expectations,
    )

    assert expectations == original


def test_field_mismatch_diagnostics_omit_values(
    validator, item
):
    violations = validator.validate(
        {**item, "name": "SENSITIVE_ACTUAL"},
        expected_fields={"name": "SENSITIVE_EXPECTED"},
    )

    assert len(violations) == 1
    assert "SENSITIVE_ACTUAL" not in violations[0].message
    assert "SENSITIVE_EXPECTED" not in violations[0].message


@pytest.mark.parametrize(
    "patch,actual_changes,expected_violations",
    [
        (
            {"quantity": 10},
            {"quantity": 10},
            [],
        ),
        (
            {"quantity": 5},
            {},
            [],
        ),
        (
            {"status": "reserved"},
            {"status": "reserved"},
            [],
        ),
        (
            {"quantity": 10},
            {},
            [(("quantity",), "field_mismatch")],
        ),
        (
            {"quantity": 10},
            {"quantity": 10, "name": "Mouse"},
            [(("name",), "field_mismatch")],
        ),
        (
            {"quantity": 10},
            {"quantity": 10, "id": 2},
            [(("id",), "id_mismatch")],
        ),
        (
            {"quantity": 10},
            {"quantity": 10, "status": "reserved"},
            [(("status",), "field_mismatch")],
        ),
        (
            {"quantity": 10},
            {"id": 2, "name": "Mouse", "status": "reserved"},
            [
                (("id",), "id_mismatch"),
                (("name",), "field_mismatch"),
                (("quantity",), "field_mismatch"),
                (("status",), "field_mismatch"),
            ],
        ),
        (
            {"quantity": 10},
            {"quantity": 10.0},
            [(("quantity",), "strict_integer")],
        ),
        (
            {"name": " Keyboard "},
            {"name": "Keyboard"},
            [(("name",), "field_mismatch")],
        ),
    ],
)
def test_cross_response_patch_semantics(
    validator,
    item,
    patch,
    actual_changes,
    expected_violations,
):
    before = copy.deepcopy(item)
    after = {**before, **actual_changes}

    original_before = copy.deepcopy(before)
    original_after = copy.deepcopy(after)
    original_patch = copy.deepcopy(patch)

    validator.assert_valid(before)

    expected_fields = {
        field: before[field]
        for field in ("name", "quantity", "status")
    }
    expected_fields.update(patch)

    violations = validator.validate(
        after,
        expected_id=before["id"],
        expected_fields=expected_fields,
    )

    assert [
        (v.path, v.code) for v in violations
    ] == expected_violations

    assert before == original_before
    assert after == original_after
    assert patch == original_patch
