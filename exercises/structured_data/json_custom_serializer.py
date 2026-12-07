
import json
from datetime import datetime, timezone
from pathlib import Path
from dataclasses import dataclass, asdict, is_dataclass
from typing import Any


@dataclass(frozen=True)
class TestResult:
    test_id: str
    passed: bool
    response_time: float


def custom_serializer(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()

    if isinstance(obj, Path):
        return obj.as_posix()

    if isinstance(obj, set):
        return sorted(obj)

    if is_dataclass(obj) and not isinstance(obj, type):
        return asdict(obj)

    raise TypeError(
        f"Unsupported serialization type: {type(obj).__name__}"
    )


execution_report = {
    "execution_id": "RUN-001",
    "timestamp": datetime.now(timezone.utc),
    "artifact_path": Path("artifacts") / "report.json",
    "browsers": {"firefox", "chromium", "webkit"},
    "results": [
        TestResult("TC-001", True, 0.85),
        TestResult("TC-002", False, 1.45),
        TestResult("TC-003", True, 0.62)
    ]
}

serialized = json.dumps(
    execution_report,
    default=custom_serializer,
    indent=4,
    sort_keys=True
)

print("--- Serialized Execution Report ---")
print(serialized)

restored = json.loads(serialized)

print("\n--- Restored Data Types ---")

for key, value in restored.items():
    print(f"{key:20} {type(value).__name__}")

print("\n--- Restored Test Result ---")
print(restored["results"][0])
print(type(restored["results"][0]).__name__)

print("\n--- Unsupported Type Validation ---")

try:
    json.dumps(
        {"binary_data": b"API response"},
        default=custom_serializer
    )
except TypeError as error:
    print(f"Expected exception: {error}")
else:
    raise AssertionError(
        "Unsupported binary data was accepted"
    )
