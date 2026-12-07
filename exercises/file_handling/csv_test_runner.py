from pathlib import Path
import csv

if __package__:
    from .csv_validator import (
        CSVValidationError,
        load_dataset
    )
else:
    from csv_validator import (
        CSVValidationError,
        load_dataset
    )


REPORT_FIELDS = (
    "id",
    "description",
    "status",
    "duration",
    "message"
)

def execute_test(record: dict) -> dict:
    failures = []

    if record["expected_status"] != record["actual_status"]:
        failures.append(
            f"Expected status {record['expected_status']}, "
            f"received {record['actual_status']}"
        )

    if (
        record["actual_response_time"]
        > record["max_response_time"]
    ):
        failures.append(
            f"Response time {record['actual_response_time']}s "
            f"exceeds limit {record['max_response_time']}s"
        )

    return {
        "id": record["id"],
        "description": record["description"],
        "status": "FAILED" if failures else "PASSED",
        "duration": record["actual_response_time"],
        "message": "; ".join(failures) if failures else "All checks passed"
    }


def execute_dataset(records: list[dict]) -> list[dict]:
    return [
        execute_test(record)
        for record in records
    ]

def write_report(
    results: list[dict],
    report_path: Path
) -> None:

    expected_fields = set(REPORT_FIELDS)

    for result in results:
        if set(result) != expected_fields:
            raise ValueError(
                f"Invalid report schema: {result!r}"
            )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with report_path.open(
        mode="w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=REPORT_FIELDS,
            extrasaction="raise"
        )

        writer.writeheader()
        writer.writerows(results)

def main() -> int:
    dataset_path = (
        Path(__file__).resolve().parent
        / "csv_test_data.csv"
    )

    try:
        records = load_dataset(dataset_path)

    except CSVValidationError as error:
        print(f"DATASET ERROR: {error}")
        return 2

    results = execute_dataset(records)

    report_path = (
        dataset_path.parent
        / "generated"
        / "csv_execution_report.csv"
    )

    try:
        write_report(results, report_path)

    except (OSError, ValueError) as error:
        print(f"REPORT ERROR: {error}")
        return 2

    print(f"Report generated: {report_path}")
    print()


    print("--- Test Execution Results ---")

    for result in results:
        print(
            f"[{result['status']}] "
            f"{result['id']} - "
            f"{result['description']}: "
            f"{result['message']}"
        )

    passed = sum(
        result["status"] == "PASSED"
        for result in results
    )

    failed = sum(
        result["status"] == "FAILED"
        for result in results
    )

    total = len(results)
    pass_rate = passed / total * 100

    print("\n--- Execution Summary ---")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Pass rate: {pass_rate:.2f}%")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
