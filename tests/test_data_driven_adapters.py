import pytest

from exercises.data_driven_framework.adapters import (
    CSVTestCase,
    build_test_cases,
)

from exercises.oop.mini_framework.models import (
    TestResult as ExecutionResult,
    TestStatus as ExecutionStatus,
)

from exercises.oop.mini_framework.runner import (
    TestRunner as ExecutionRunner,
)

from exercises.oop.mini_framework.test_cases import (
    BaseTestCase,
)


@pytest.fixture
def valid_record():

    return {
        "id": "TC-001",
        "description": "Validate API response",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.5,
    }


@pytest.mark.parametrize(
    "actual_status,response_time,expected_verdict,messages",
    [
        pytest.param(
            200, 0.5, ExecutionStatus.PASSED,
            ["All checks passed"],
            id="all-validations-passed",
        ),
        pytest.param(
            404, 0.5, ExecutionStatus.FAILED,
            ["Expected status 200"],
            id="incorrect-status",
        ),
        pytest.param(
            200, 1.5, ExecutionStatus.FAILED,
            ["exceeds limit"],
            id="response-time-exceeded",
        ),
        pytest.param(
            404, 1.5, ExecutionStatus.FAILED,
            ["Expected status 200", "exceeds limit"],
            id="multiple-validation-failures",
        ),
        pytest.param(
            200, 1.0, ExecutionStatus.PASSED,
            ["All checks passed"],
            id="response-time-boundary",
        ),
    ],
)
def test_adapter_execution(
    valid_record,
    actual_status,
    response_time,
    expected_verdict,
    messages,
):

    valid_record["actual_status"] = actual_status
    valid_record["actual_response_time"] = response_time

    test_case = CSVTestCase(valid_record)

    result = test_case.execute()

    assert isinstance(test_case, BaseTestCase)
    assert isinstance(result, ExecutionResult)

    assert result.test_id == "TC-001"
    assert result.status is expected_verdict

    for message in messages:
        assert message in result.message


def test_adapter_record_isolation(valid_record):

    test_case = CSVTestCase(valid_record)

    valid_record["id"] = "TC-999"
    valid_record["actual_status"] = 500
    valid_record["actual_response_time"] = 10.0

    result = test_case.execute()

    assert result.test_id == "TC-001"
    assert result.status is ExecutionStatus.PASSED


def test_build_test_cases(valid_record):

    records = [
        valid_record,
        {
            **valid_record,
            "id": "TC-002",
            "actual_status": 404,
        },
    ]

    test_cases = build_test_cases(records)

    assert len(test_cases) == 2

    assert all(
        isinstance(test_case, BaseTestCase)
        for test_case in test_cases
    )

    assert [
        test_case.test_id
        for test_case in test_cases
    ] == ["TC-001", "TC-002"]


def test_runner_integration(valid_record):

    records = [
        valid_record,
        {
            **valid_record,
            "id": "TC-002",
            "actual_status": 404,
        },
        {
            **valid_record,
            "id": "TC-003",
            "actual_response_time": 2.0,
        },
    ]

    test_cases = build_test_cases(records)

    runner = ExecutionRunner()

    results = runner.run(test_cases)

    assert len(results) == 3

    assert [
        result.test_id for result in results
    ] == ["TC-001", "TC-002", "TC-003"]

    assert [
        result.status for result in results
    ] == [
        ExecutionStatus.PASSED,
        ExecutionStatus.FAILED,
        ExecutionStatus.FAILED,
    ]


def test_empty_adapter_dataset():

    assert build_test_cases([]) == []