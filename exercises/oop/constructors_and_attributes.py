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


test_case_1 = TestCase("TC-001", 200, 200)
test_case_2 = TestCase("TC-002", 200, 404)

print(test_case_1.test_id)
print(test_case_1.expected_status)
print(test_case_1.actual_status)

print(test_case_2.test_id)
print(test_case_2.expected_status)
print(test_case_2.actual_status)

print("\n--- Attribute modification ---")

test_case_1.actual_status = 500

print(test_case_1.actual_status)
print(test_case_2.actual_status)

print("\n--- Object inspection ---")

print(vars(test_case_1))
print(vars(test_case_2))

print("\n--- Attribute inspection ---")

print(hasattr(test_case_1, "test_id"))
print(hasattr(test_case_1, "response_time"))