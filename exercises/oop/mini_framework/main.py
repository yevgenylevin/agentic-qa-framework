from pathlib import Path

from .clients import (
    SimulatedAPIClient,
    SimulatedUIClient
)

from .validators import (
    StatusValidator,
    TitleValidator,
    PerformanceValidator
)

from .test_cases import (
    BaseTestCase,
    APITestCase,
    UITestCase,
    PerformanceTestCase
)

from .runner import TestRunner
from .reporter import TestReporter

def build_test_suite() -> list[BaseTestCase]:
    api_client = SimulatedAPIClient({
        "/users": {
            "status_code": 200,
            "response_time": 0.45
        },
        "/admin": {
            "status_code": 403,
            "response_time": 1.25
        }
    })

    ui_client = SimulatedUIClient({
        "/login": "Login",
        "/dashboard": "Dashboard"
    })

    status_validator = StatusValidator()
    title_validator = TitleValidator()
    performance_validator = PerformanceValidator()

    return [
        APITestCase(
            "API-001", "/users", 200,
            api_client, status_validator
        ),
        APITestCase(
            "API-002", "/admin", 200,
            api_client, status_validator
        ),
        APITestCase(
            "API-003", "/missing", 200,
            api_client, status_validator
        ),
        UITestCase(
            "UI-001", "/login", "Login",
            ui_client, title_validator
        ),
        UITestCase(
            "UI-002", "/dashboard", "Login",
            ui_client, title_validator
        ),
        UITestCase(
            "UI-003", "/missing", "Login",
            ui_client, title_validator
        ),
        PerformanceTestCase(
            "PERF-001", "/users", 1.0,
            api_client, performance_validator
        ),
        PerformanceTestCase(
            "PERF-002", "/admin", 1.0,
            api_client, performance_validator
        ),
        PerformanceTestCase(
            "PERF-003", "/missing", 1.0,
            api_client, performance_validator
        )
    ]

def main() -> int:
    test_cases = build_test_suite()

    runner = TestRunner()
    reporter = TestReporter()

    print("=== Agentic QA Mini Framework ===")
    print(f"Executing {len(test_cases)} test cases\n")

    results = runner.run(test_cases)

    for result in results:
        print(
            f"{result.test_id:<10} | "
            f"{result.status.value:<6} | "
            f"{result.message}"
        )

    summary = reporter.generate_summary(results)

    print("\n--- Execution summary ---")

    print(f"Total:     {summary['total']}")
    print(f"Passed:    {summary['passed']}")
    print(f"Failed:    {summary['failed']}")
    print(f"Errors:    {summary['errors']}")
    print(f"Pass rate: {summary['pass_rate']:.2f}%")

    output_path = (
        Path(__file__).resolve().parent
        / "output"
        / "execution_report.json"
    )

    reporter.save_json(results, output_path)

    print(f"\nReport saved: {output_path}")

    if summary["errors"] > 0:
        return 2

    if summary["failed"] > 0:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())