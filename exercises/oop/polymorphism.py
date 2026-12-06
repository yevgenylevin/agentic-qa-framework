from abc import ABC, abstractmethod


class BaseTestCase(ABC):
    def __init__(self, test_id: str):
        self.test_id = test_id

    @abstractmethod
    def validate(self) -> bool:
        pass

    def get_result(self) -> str:
        return "PASSED" if self.validate() else "FAILED"


class APITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        expected_status: int,
        actual_status: int
    ):
        super().__init__(test_id)
        self.expected_status = expected_status
        self.actual_status = actual_status

    def validate(self) -> bool:
        return self.expected_status == self.actual_status


class UITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        expected_title: str,
        actual_title: str
    ):
        super().__init__(test_id)
        self.expected_title = expected_title
        self.actual_title = actual_title

    def validate(self) -> bool:
        return self.expected_title == self.actual_title


class PerformanceTestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        max_response_time: float,
        actual_response_time: float
    ):
        super().__init__(test_id)
        self.max_response_time = max_response_time
        self.actual_response_time = actual_response_time

    def validate(self) -> bool:
        return (
            self.actual_response_time
            <= self.max_response_time
        )

test_cases = [
    APITestCase("API-001", 200, 200),
    APITestCase("API-002", 200, 404),
    UITestCase("UI-001", "Dashboard", "Dashboard"),
    UITestCase("UI-002", "Dashboard", "Login"),
    PerformanceTestCase("PERF-001", 1.0, 0.8),
    PerformanceTestCase("PERF-002", 1.0, 1.3)
]

passed = 0
failed = 0

print("--- Unified test execution ---")

for test in test_cases:
    result = test.get_result()

    print(
        f"{test.test_id} | "
        f"{type(test).__name__} | "
        f"{result}"
    )

    if result == "PASSED":
        passed += 1
    else:
        failed += 1

print("\n--- Execution summary ---")
print(f"Total: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

print("\n--- Abstract class instantiation ---")

try:
    base_test = BaseTestCase("BASE-001")
except TypeError as error:
    print(f"Instantiation rejected: {error}")


class IncompleteTestCase(BaseTestCase):
    pass


print("\n--- Incomplete implementation ---")

try:
    incomplete_test = IncompleteTestCase("INC-001")
except TypeError as error:
    print(f"Instantiation rejected: {error}")

print("\n--- Abstract method inspection ---")

print(BaseTestCase.__abstractmethods__)
print(IncompleteTestCase.__abstractmethods__)
print(APITestCase.__abstractmethods__)
print(UITestCase.__abstractmethods__)
print(PerformanceTestCase.__abstractmethods__)