
import json
from datetime import datetime, timezone
from pathlib import Path


class TestResult:
    def __init__(self, test_id: str, passed: bool):
        self.test_id = test_id
        self.passed = passed


test_data = {
    "dictionary": {"status": 200},
    "list": [200, 201, 404],
    "tuple": (1920, 1080),
    "set": {"chromium", "firefox"},
    "datetime": datetime.now(timezone.utc),
    "path": Path("artifacts/report.json"),
    "custom_object": TestResult("TC-001", True),
    "bytes": b"API response"
}

successful = 0
failed = 0

for name, value in test_data.items():
    print(f"\n--- {name} ---")
    print(f"Original type: {type(value).__name__}")

    try:
        serialized = json.dumps(value)
    except TypeError as error:
        failed += 1
        print(f"Serialization failed: {error}")
    else:
        successful += 1
        print(f"Serialization successful: {serialized}")

print("\n--- Execution Summary ---")
print(f"Total: {len(test_data)}")
print(f"Successful: {successful}")
print(f"Failed: {failed}")
