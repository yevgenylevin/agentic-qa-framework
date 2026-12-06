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


class ExternalTestCase:
    def __init__(self, test_id: str, result: str):
        self.test_id = test_id
        self.result = result

    def get_result(self) -> str:
        return self.result


def execute_tests(test_cases: list) -> None:
    for test in test_cases:
        print(f"{test.test_id}: {test.get_result()}")

api_test = APITestCase("API-001", 200, 200)

external_test = ExternalTestCase(
    "EXT-001",
    "FAILED"
)

print("--- Inheritance inspection ---")

print(isinstance(api_test, BaseTestCase))
print(isinstance(external_test, BaseTestCase))

print("\n--- Duck typing execution ---")

execute_tests([api_test, external_test])

class DatabaseTestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        expected_rows: int,
        actual_rows: int
    ):
        super().__init__(test_id)
        self.expected_rows = expected_rows
        self.actual_rows = actual_rows

    def validate(self) -> bool:
        return self.expected_rows == self.actual_rows


database_test = DatabaseTestCase(
    "DB-001",
    10,
    10
)

print("\n--- Framework extension ---")

execute_tests([
    api_test,
    external_test,
    database_test
])

class InvalidTestCase:
    def __init__(self, test_id: str):
        self.test_id = test_id


invalid_test = InvalidTestCase("INVALID-001")

print("\n--- Interface violation ---")

try:
    execute_tests([invalid_test])
except AttributeError as error:
    print(f"Interface violation: {error}")
