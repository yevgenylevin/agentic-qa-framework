class TestCase:
    def __init__(
        self,
        test_id: str,
        expected_status: int,
        actual_status: int
    ):
        self.test_id = test_id
        self.expected_status = expected_status
        self.actual_status = actual_status

    def validate(self) -> bool:
        return self.expected_status == self.actual_status

    def get_result(self) -> str:
        if self.validate():
            return "PASSED"

        return "FAILED"

    def update_actual_status(self, status: int) -> None:
        self.actual_status = status

    def get_summary(self) -> dict:
        return {
            "test_id": self.test_id,
            "expected_status": self.expected_status,
            "actual_status": self.actual_status,
            "result": self.get_result()
        }


test_case_1 = TestCase("TC-001", 200, 200)
test_case_2 = TestCase("TC-002", 200, 404)

print("--- Initial results ---")

print(test_case_1.get_summary())
print(test_case_2.get_summary())

print("\n--- Updating test status ---")

test_case_2.update_actual_status(200)

print(test_case_2.get_summary())

print("\n--- Regression validation ---")

print(test_case_1.get_summary())

print("\n--- Bound methods ---")

print(test_case_1.validate)
print(TestCase.validate)

print(test_case_1.validate())
print(TestCase.validate(test_case_1))

print(test_case_1.validate.__self__ is test_case_1)
print(test_case_1.validate.__func__ is TestCase.validate)