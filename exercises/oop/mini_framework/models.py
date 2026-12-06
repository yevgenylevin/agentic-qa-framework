from dataclasses import dataclass
from enum import Enum


class TestStatus(Enum):
    PASSED = "PASSED"
    FAILED = "FAILED"
    ERROR = "ERROR"


@dataclass(frozen=True)
class TestResult:
    test_id: str
    status: TestStatus
    message: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.test_id, str):
            raise TypeError("Test ID must be a string")

        if not self.test_id.strip():
            raise ValueError("Test ID cannot be empty")

        if not isinstance(self.status, TestStatus):
            raise TypeError("Status must be a TestStatus")

        if not isinstance(self.message, str):
            raise TypeError("Message must be a string")

if __name__ == "__main__":
    print("--- Enum inspection ---")

    for status in TestStatus:
        print(status.name, status.value)

    print("\n--- Result creation ---")

    result_1 = TestResult(
        "TC-001",
        TestStatus.PASSED
    )

    result_2 = TestResult(
        "TC-001",
        TestStatus.PASSED
    )

    print(result_1)
    print(result_1.status)
    print(result_1.status.value)

    print("\n--- Equality and identity ---")

    print(result_1 == result_2)
    print(result_1 is result_2)

    print("\n--- Immutability validation ---")

    try:
        result_1.status = TestStatus.FAILED
    except AttributeError as error:
        print(type(error).__name__)
        print(error)

    print("\n--- Invalid status validation ---")

    try:
        TestResult("TC-002", "PASSED")
    except TypeError as error:
        print(error)

    print("\n--- Invalid test ID validation ---")

    try:
        TestResult("", TestStatus.PASSED)
    except ValueError as error:
        print(error)

    print("\n--- Final result ---")

    print(result_1)