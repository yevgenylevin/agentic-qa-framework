import pytest

from exercises.data_driven_framework.orchestrator import (
    determine_exit_code,
)


@pytest.mark.parametrize(
    "passed,failed,errors,expected_exit_code",
    [
        pytest.param(
            5, 0, 0, 0,
            id="all-passed",
        ),
        pytest.param(
            3, 2, 0, 1,
            id="test-failures",
        ),
        pytest.param(
            4, 0, 1, 2,
            id="execution-error",
        ),
        pytest.param(
            3, 1, 1, 2,
            id="error-priority-over-failure",
        ),
    ],
)
def test_exit_code_contract(
    passed,
    failed,
    errors,
    expected_exit_code,
):

    summary = {
        "passed": passed,
        "failed": failed,
        "errors": errors,
    }

    assert (
        determine_exit_code(summary)
        == expected_exit_code
    )