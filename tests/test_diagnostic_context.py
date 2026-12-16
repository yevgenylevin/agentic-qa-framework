import json
import secrets
from dataclasses import FrozenInstanceError, replace
from uuid import UUID, uuid1

import pytest

from exercises.diagnostics.context import (
    DiagnosticContext,
    new_identity,
    restore_identity,
)


@pytest.fixture
def diagnostic_context():
    return DiagnosticContext(
        run_id=new_identity(),
        worker_id=new_identity(),
        test_id=new_identity(),
    )


def test_generated_identity():
    identity = new_identity()

    assert type(identity) is UUID
    assert identity.version == 4
    assert len(identity.hex) == 32


def test_generated_identities_are_distinct():
    identities = {new_identity() for _ in range(1000)}

    assert len(identities) == 1000


def test_context_projection(diagnostic_context):
    assert diagnostic_context.to_dict() == {
        "run_id": diagnostic_context.run_id.hex,
        "worker_id": diagnostic_context.worker_id.hex,
        "test_id": diagnostic_context.test_id.hex,
    }


def test_context_is_immutable(diagnostic_context):
    with pytest.raises(FrozenInstanceError):
        diagnostic_context.test_id = new_identity()


def test_context_projection_is_independent(diagnostic_context):
    projection = diagnostic_context.to_dict()
    projection["test_id"] = "unexpected"

    assert diagnostic_context.to_dict()["test_id"] == diagnostic_context.test_id.hex


def test_identity_transport_roundtrip():
    identity = new_identity()

    assert restore_identity(identity.hex) == identity


@pytest.mark.parametrize(
    "value",
    [
        None,
        123,
        "",
        "invalid",
        "x" * 32,
        "0" * 32,
        "f" * 100,
    ],
)
def test_invalid_transported_identity(value):
    with pytest.raises(ValueError):
        restore_identity(value)


def test_noncanonical_transported_identity():
    identity = UUID(hex="abcdefabcdef4abc8defabcdefabcdef")

    with pytest.raises(ValueError):
        restore_identity(identity.hex.upper())


def test_wrong_uuid_version_rejected(diagnostic_context):
    with pytest.raises(ValueError):
        replace(diagnostic_context, run_id=uuid1())


@pytest.mark.parametrize(
    "field",
    ["run_id", "worker_id", "test_id"],
)
def test_sensitive_context_input_rejected(diagnostic_context, field):
    sentinel = secrets.token_hex(24)

    with pytest.raises(TypeError) as captured:
        replace(diagnostic_context, **{field: sentinel})

    if sentinel in str(captured.value):
        pytest.fail(
            "Sensitive diagnostic_context input disclosed",
            pytrace=False,
        )


def test_sensitive_transport_input_rejected():
    sentinel = secrets.token_hex(24)

    with pytest.raises(ValueError) as captured:
        restore_identity(sentinel)

    if sentinel in str(captured.value):
        pytest.fail(
            "Sensitive transport input disclosed",
            pytrace=False,
        )


@pytest.mark.parametrize(
    "field,source",
    [
        ("worker_id", "run_id"),
        ("test_id", "run_id"),
        ("test_id", "worker_id"),
    ],
)
def test_duplicate_context_identities_rejected(
    diagnostic_context, field, source
):
    with pytest.raises(ValueError):
        replace(diagnostic_context, **{field: getattr(diagnostic_context, source)})


def test_context_is_json_serializable(diagnostic_context):
    assert json.loads(
        json.dumps(diagnostic_context.to_dict())
    ) == diagnostic_context.to_dict()


def test_transport_rejects_hyphenated_uuid():
    with pytest.raises(ValueError):
        restore_identity(str(new_identity()))
