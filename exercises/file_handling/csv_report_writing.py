import csv
from pathlib import Path
from tempfile import TemporaryDirectory

test_results = [
    {
        "id": "TC-001",
        "status": "PASSED",
        "duration": 0.8,
        "message": "Login successful"
    },
    {
        "id": "TC-002",
        "status": "FAILED",
        "duration": 0.5,
        "message": "Expected 200, received 401"
    },
    {
        "id": "TC-003",
        "status": "ERROR",
        "duration": 0.0,
        "message": "Connection refused"
    }
]

fieldnames = [
    "id",
    "status",
    "duration",
    "message"
]

with TemporaryDirectory() as temp_dir:
    report_path = Path(temp_dir) / "test_results.csv"

    with report_path.open(
        mode="w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(test_results)

    print(f"Report created: {report_path.is_file()}")

    print("\n--- Generated CSV Report ---")
    print(report_path.read_text(encoding="utf-8"))

    print("--- Reading Generated Report ---")

    with report_path.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            print(row)
