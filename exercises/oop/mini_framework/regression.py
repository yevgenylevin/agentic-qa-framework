import json

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from .models import TestResult, TestStatus

from .clients import (
    APIClientProtocol,
    SimulatedAPIClient
)

from .validators import StatusValidator

from .test_cases import APITestCase

from .runner import TestRunner
from .reporter import TestReporter

from .main import build_test_suite, main

def test_full_execution() -> None:
    runner = TestRunner()
    reporter = TestReporter()

    test_cases = build_test_suite()

    results = runner.run(test_cases)

    assert len(results) == 9

    expected_statuses = [
        TestStatus.PASSED,
        TestStatus.FAILED,
        TestStatus.ERROR
    ] * 3

    assert [
        result.status for result in results
    ] == expected_statuses

    assert [
        result.test_id for result in results
    ] == [
        test.test_id for test in test_cases
    ]

    assert reporter.generate_summary(results) == {
        "total": 9,
        "passed": 3,
        "failed": 3,
        "errors": 3,
        "pass_rate": 33.33
    }

def test_dependency_interaction() -> None:
    client = Mock(spec=APIClientProtocol)

    client.get.return_value = {
        "status_code": 200
    }

    test_case = APITestCase(
        "API-REG-001",
        "/health",
        200,
        client,
        StatusValidator()
    )

    result = test_case.execute()

    assert result.status is TestStatus.PASSED

    assert result.test_id == "API-REG-001"

    client.get.assert_called_once_with("/health")

def test_connection_failure() -> None:
    client = Mock(spec=APIClientProtocol)

    client.get.side_effect = ConnectionError(
        "Simulated network failure"
    )

    test_case = APITestCase(
        "API-REG-002",
        "/health",
        200,
        client,
        StatusValidator()
    )

    result = test_case.execute()

    assert result.status is TestStatus.ERROR

    assert "ConnectionError" in result.message

    assert "Simulated network failure" in result.message

    client.get.assert_called_once_with("/health")

def test_json_persistence() -> None:
    reporter = TestReporter()

    results = [
        TestResult(
            "REG-001",
            TestStatus.PASSED,
            "Regression successful"
        )
    ]

    with TemporaryDirectory() as directory:

        output_path = (
            Path(directory) / "report.json"
        )

        reporter.save_json(
            results,
            output_path
        )

        assert output_path.exists()

        with output_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            loaded_report = json.load(file)

        assert loaded_report == (
            reporter.generate_report(results)
        )

    assert not output_path.exists()

def test_exit_codes() -> None:
    scenarios = [
        ([TestStatus.PASSED], 0),
        ([TestStatus.FAILED], 1),
        ([TestStatus.ERROR], 2),
        (
            [
                TestStatus.FAILED,
                TestStatus.ERROR
            ],
            2
        )
    ]

    for statuses, expected_code in scenarios:

        results = [
            TestResult(
                f"EXIT-{index}",
                status
            )
            for index, status in enumerate(statuses)
        ]

        with patch(
            "mini_framework.main.TestRunner.run",
            return_value=results
        ):
            with patch(
                "mini_framework.main.TestReporter.save_json"
            ):
                with patch("builtins.print"):

                    actual_code = main()

        assert actual_code == expected_code

def run_regression() -> int:
    regression_tests = [
        test_full_execution,
        test_dependency_interaction,
        test_connection_failure,
        test_json_persistence,
        test_exit_codes
    ]

    passed = 0
    failed = 0
    errors = 0

    print("=== Framework Regression Suite ===\n")

    for test in regression_tests:

        try:
            test()

        except AssertionError as error:
            failed += 1

            print(
                f"FAILED: {test.__name__}: {error}"
            )

        except Exception as error:
            errors += 1

            print(
                f"ERROR: {test.__name__}: "
                f"{type(error).__name__}: {error}"
            )

        else:
            passed += 1

            print(f"PASSED: {test.__name__}")

    print("\n--- Regression summary ---")

    print(f"Total:  {len(regression_tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")

    if errors:
        return 2

    if failed:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(run_regression())
