import json

from pathlib import Path

from .models import TestResult, TestStatus


class TestReporter:
    def generate_summary(
        self,
        results: list[TestResult]
    ) -> dict:

        total = len(results)

        passed = sum(
            result.status is TestStatus.PASSED
            for result in results
        )

        failed = sum(
            result.status is TestStatus.FAILED
            for result in results
        )

        errors = sum(
            result.status is TestStatus.ERROR
            for result in results
        )

        pass_rate = (
            round(passed / total * 100, 2)
            if total > 0
            else 0.0
        )

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": pass_rate
        }

    def generate_report(
        self,
        results: list[TestResult]
    ) -> dict:

        return {
            "summary": self.generate_summary(results),
            "results": [
                {
                    "test_id": result.test_id,
                    "status": result.status.value,
                    "message": result.message
                }
                for result in results
            ]
        }

    def save_json(
        self,
        results: list[TestResult],
        output_path: Path
    ) -> None:

        report = self.generate_report(results)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

if __name__ == "__main__":
    reporter = TestReporter()

    results = [
        TestResult(
            "TC-001",
            TestStatus.PASSED,
            "Status matched"
        ),
        TestResult(
            "TC-002",
            TestStatus.FAILED,
            "Unexpected status"
        ),
        TestResult(
            "TC-003",
            TestStatus.ERROR,
            "Connection unavailable"
        ),
        TestResult(
            "TC-004",
            TestStatus.PASSED,
            "Title matched"
        )
    ]

    print("--- Execution summary ---")

    summary = reporter.generate_summary(results)

    print(summary)

    assert summary == {
        "total": 4,
        "passed": 2,
        "failed": 1,
        "errors": 1,
        "pass_rate": 50.0
    }

    print("Summary validation: PASSED")

    print("\n--- Detailed report ---")

    report = reporter.generate_report(results)

    print(json.dumps(report, indent=4))

    assert len(report["results"]) == 4

    assert report["results"][0]["status"] == "PASSED"

    assert report["summary"] == summary

    print("Detailed report validation: PASSED")

    print("\n--- JSON report generation ---")

    output_path = (
        Path(__file__).resolve().parent
        / "output"
        / "test_report.json"
    )

    reporter.save_json(results, output_path)

    assert output_path.exists()

    print(f"Report created: {output_path}")

    print("\n--- JSON round-trip validation ---")

    with output_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        loaded_report = json.load(file)

    assert loaded_report == report

    print("JSON round-trip validation: PASSED")

    print("\n--- Empty report validation ---")

    empty_summary = reporter.generate_summary([])

    assert empty_summary == {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "pass_rate": 0.0
    }

    print("Empty report validation: PASSED")

    print("\n--- Pass rate boundary validation ---")

    all_passed = [
        TestResult("TC-001", TestStatus.PASSED),
        TestResult("TC-002", TestStatus.PASSED)
    ]

    assert (
        reporter.generate_summary(all_passed)["pass_rate"]
        == 100.0
    )

    all_failed = [
        TestResult("TC-001", TestStatus.FAILED),
        TestResult("TC-002", TestStatus.ERROR)
    ]

    assert (
        reporter.generate_summary(all_failed)["pass_rate"]
        == 0.0
    )

    rounding_results = [
        TestResult("TC-001", TestStatus.PASSED),
        TestResult("TC-002", TestStatus.FAILED),
        TestResult("TC-003", TestStatus.ERROR)
    ]

    assert (
        reporter.generate_summary(rounding_results)["pass_rate"]
        == 33.33
    )

    print("Pass rate boundary validation: PASSED")

    print("\nAll reporter regression checks passed")