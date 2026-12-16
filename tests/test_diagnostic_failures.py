import json
import secrets

import pytest

from exercises.diagnostics.failures import (
    ErrorCategory,
    FailureSummary,
    MAX_FAILURE_MEMBERS,
    summarize_failure,
)
from exercises.gad.environment import finish_gad_operation


@pytest.mark.parametrize(
    "exception_type,category",
    [
        (AssertionError, ErrorCategory.ASSERTION),
        (TimeoutError, ErrorCategory.TIMEOUT),
        (OSError, ErrorCategory.IO),
        (ValueError, ErrorCategory.VALUE),
        (TypeError, ErrorCategory.TYPE),
        (RuntimeError, ErrorCategory.RUNTIME),
        (KeyboardInterrupt, ErrorCategory.INTERRUPTED),
        (SystemExit, ErrorCategory.SYSTEM_EXIT),
        (Exception, ErrorCategory.OTHER),
    ],
)
def test_failure_classification(exception_type, category):
    summary = summarize_failure(exception_type())

    assert summary.categories == (category,)
    assert summary.truncated is False
    assert summary.has_notes is False


def test_sensitive_exception_content_excluded():
    sentinel = secrets.token_hex(24)

    error = RuntimeError(sentinel)
    error.add_note(sentinel)
    error.__cause__ = ValueError(sentinel)

    summary = summarize_failure(error)
    payload = json.dumps(summary.to_dict())

    if sentinel in payload:
        pytest.fail("Sensitive failure content disclosed", pytrace=False)

    assert summary.categories == (ErrorCategory.RUNTIME,)
    assert summary.has_notes is True


def test_unknown_exception_does_not_expose_class_name():
    sentinel = secrets.token_hex(24)

    exception_type = type(sentinel, (Exception,), {})
    summary = summarize_failure(exception_type(sentinel))

    if sentinel in json.dumps(summary.to_dict()):
        pytest.fail("Sensitive exception type disclosed", pytrace=False)

    assert summary.categories == (ErrorCategory.OTHER,)


def test_nested_exception_group_preserves_order():
    error = ExceptionGroup(
        "combined failure",
        [
            ExceptionGroup(
                "nested failure",
                [AssertionError(), RuntimeError()],
            ),
            OSError(),
        ],
    )

    summary = summarize_failure(error)

    assert summary.categories == (
        ErrorCategory.ASSERTION,
        ErrorCategory.RUNTIME,
        ErrorCategory.IO,
    )

    assert summary.truncated is False


def test_existing_gad_cleanup_failure_preservation():
    primary = AssertionError("synthetic operation failure")
    secondary = RuntimeError("synthetic cleanup failure")

    def cleanup():
        raise secondary

    with pytest.raises(BaseExceptionGroup) as captured:
        with finish_gad_operation(cleanup, "combined failure"):
            raise primary

    assert captured.value.exceptions[0] is primary
    assert captured.value.exceptions[1] is secondary

    summary = summarize_failure(captured.value)

    assert summary.categories == (
        ErrorCategory.ASSERTION,
        ErrorCategory.RUNTIME,
    )


def test_group_member_limit():
    error = ExceptionGroup(
        "large group",
        [RuntimeError() for _ in range(100)],
    )

    summary = summarize_failure(error)

    assert len(summary.categories) == MAX_FAILURE_MEMBERS
    assert summary.truncated is True


def test_group_at_exact_member_limit():
    error = ExceptionGroup(
        "bounded group",
        [RuntimeError() for _ in range(MAX_FAILURE_MEMBERS)],
    )

    summary = summarize_failure(error)

    assert len(summary.categories) == MAX_FAILURE_MEMBERS
    assert summary.truncated is False


def test_group_depth_limit():
    error = RuntimeError()

    for _ in range(100):
        error = ExceptionGroup("nested", [error])

    summary = summarize_failure(error)

    assert summary.categories == (ErrorCategory.GROUP,)
    assert summary.truncated is True


def test_invalid_exception_rejected():
    with pytest.raises(TypeError):
        summarize_failure("not an exception")


def test_unapproved_failure_category_rejected():
    with pytest.raises(ValueError):
        FailureSummary(("runtime",), False, False)


def test_empty_failure_summary_rejected():
    with pytest.raises(ValueError):
        FailureSummary((), False, False)


def test_invalid_summary_flags_rejected():
    with pytest.raises(TypeError):
        FailureSummary((ErrorCategory.RUNTIME,), 1, False)


def test_summary_projection_is_independent():
    summary = summarize_failure(RuntimeError())

    projection = summary.to_dict()
    projection["categories"].append("unexpected")

    assert summary.to_dict()["categories"] == ["runtime"]


def test_group_node_budget():
    branch = RuntimeError()

    for _ in range(6):
        branch = ExceptionGroup("nested", [branch])

    error = ExceptionGroup("wide nested group", [branch] * 8)

    summary = summarize_failure(error)

    assert summary.truncated is True
    assert summary.categories == (ErrorCategory.RUNTIME,) * 4


def test_group_at_exact_node_budget():
    branch = RuntimeError()

    for _ in range(6):
        branch = ExceptionGroup("nested", [branch])

    tail = RuntimeError()

    for _ in range(2):
        tail = ExceptionGroup("nested", [tail])

    error = ExceptionGroup(
        "bounded nested group",
        [branch] * 4 + [tail],
    )

    summary = summarize_failure(error)

    assert summary.truncated is False
    assert summary.categories == (ErrorCategory.RUNTIME,) * 5
