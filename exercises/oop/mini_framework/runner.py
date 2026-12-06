from .models import TestResult
from .test_cases import BaseTestCase


class TestRunner:
    def run(
        self,
        test_cases: list[BaseTestCase]
    ) -> list[TestResult]:

        results = []

        for test in test_cases:
            result = test.execute()

            if not isinstance(result, TestResult):
                raise TypeError(
                    f"{test.test_id}: "
                    "Invalid result type"
                )

            if result.test_id != test.test_id:
                raise ValueError(
                    f"{test.test_id}: "
                    "Result ID does not match test ID"
                )

            results.append(result)

        return results

if __name__ == "__main__":
    from .models import TestStatus
    from .clients import SimulatedAPIClient
    from .validators import StatusValidator
    from .test_cases import APITestCase

    client = SimulatedAPIClient({
        "/users": {
            "status_code": 200
        },
        "/admin": {
            "status_code": 403
        }
    })

    validator = StatusValidator()

    test_cases = [
        APITestCase(
            "API-001", "/users", 200,
            client, validator
        ),
        APITestCase(
            "API-002", "/admin", 200,
            client, validator
        ),
        APITestCase(
            "API-003", "/missing", 200,
            client, validator
        )
    ]

    runner = TestRunner()

    print("--- Runner execution ---")

    results = runner.run(test_cases)

    for result in results:
        print(
            f"{result.test_id}: "
            f"{result.status.value}"
        )

    assert len(results) == 3

    assert [result.status for result in results] == [
        TestStatus.PASSED,
        TestStatus.FAILED,
        TestStatus.ERROR
    ]

    print("Runner integration: PASSED")

    print("\n--- Empty execution ---")

    empty_results = runner.run([])

    print(empty_results)

    assert empty_results == []

    print("Empty execution: PASSED")

    print("\n--- Repeated execution ---")

    second_results = runner.run(test_cases)

    assert results == second_results
    assert results is not second_results

    print("Repeated execution: PASSED")

    print("\n--- Result collection isolation ---")

    second_results.clear()

    assert len(results) == 3
    assert len(second_results) == 0

    print("Result collection isolation: PASSED")

    print("\n--- Invalid return type ---")

    class BrokenTestCase(BaseTestCase):
        def execute(self):
            return "PASSED"

    broken_test = BrokenTestCase("BROKEN-001")

    try:
        runner.run([broken_test])

    except TypeError as error:
        print(f"Contract violation detected: {error}")

    else:
        raise AssertionError(
            "Invalid result type accepted"
        )

    print("\n--- Incorrect result identity ---")

    class WrongIdentityTestCase(BaseTestCase):
        def execute(self) -> TestResult:
            return TestResult(
                "WRONG-ID",
                TestStatus.PASSED
            )

    wrong_test = WrongIdentityTestCase("TC-001")

    try:
        runner.run([wrong_test])

    except ValueError as error:
        print(f"Contract violation detected: {error}")

    else:
        raise AssertionError(
            "Incorrect result identity accepted"
        )

    print("\nAll runner regression checks passed")
