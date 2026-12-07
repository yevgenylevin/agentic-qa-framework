
import json
from pathlib import Path
from tempfile import TemporaryDirectory


execution_report = {
    "execution_id": "RUN-001",
    "environment": "staging",
    "results": [
        {"test_id": "TC-001", "status": "PASSED"},
        {"test_id": "TC-002", "status": "FAILED"},
        {"test_id": "TC-003", "status": "PASSED"}
    ]
}


with TemporaryDirectory() as temp_dir:
    report_path = Path(temp_dir) / "report.json"

    print("--- Initial File State ---")
    print(f"Exists: {report_path.exists()}")

    with report_path.open("w", encoding="utf-8") as file:
        write_result = json.dump(
            execution_report,
            file,
            indent=4,
            sort_keys=True
        )

    print("\n--- File Information ---")
    print(f"Path: {report_path}")
    print(f"Exists: {report_path.exists()}")
    print(f"Size: {report_path.stat().st_size} bytes")
    print(f"Return value: {write_result}")

    print("\n--- Raw File Content ---")
    raw_content = report_path.read_text(encoding="utf-8")
    print(raw_content)
    print(f"Raw content type: {type(raw_content).__name__}")

    with report_path.open("r", encoding="utf-8") as file:
        restored_report = json.load(file)

    print("\n--- Deserialized Report ---")
    print(restored_report)
    print(f"Restored type: {type(restored_report).__name__}")

    print("\n--- Validation ---")
    print(f"Values equal: {execution_report == restored_report}")
    print(f"Same object: {execution_report is restored_report}")

    restored_report["results"].append(
        {"test_id": "TC-004", "status": "ERROR"}
    )

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(restored_report, file, indent=4, sort_keys=True)

    with report_path.open("r", encoding="utf-8") as file:
        updated_report = json.load(file)

    print("\n--- Updated Report ---")
    print(f"Original results: {len(execution_report['results'])}")
    print(f"Persisted results: {len(updated_report['results'])}")
    print(f"Last result: {updated_report['results'][-1]}")

print("\n--- Cleanup Validation ---")
print(f"File exists: {report_path.exists()}")
print(f"Directory exists: {report_path.parent.exists()}")
