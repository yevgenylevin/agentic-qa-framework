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

    @property
    def expected_status(self) -> int:
        return self._expected_status

    @expected_status.setter
    def expected_status(self, status: int) -> None:
        self._validate_status(status)
        self._expected_status = status

    @property
    def actual_status(self) -> int:
        return self._actual_status

    @actual_status.setter
    def actual_status(self, status: int) -> None:
        self._validate_status(status)
        self._actual_status = status

    def _validate_status(self, status: int) -> None:
        if type(status) is not int:
            raise TypeError("HTTP status must be an integer")

        if not 100 <= status <= 599:
            raise ValueError("HTTP status must be between 100 and 599")

    def validate(self) -> bool:
        return self.expected_status == self.actual_status

    @property
    def result(self) -> str:
        return "PASSED" if self.validate() else "FAILED"

test_case = TestCase("TC-001", 200, 404)

print("--- Initial state ---")
print(test_case.expected_status)
print(test_case.actual_status)
print(test_case.result)

print("\n--- Valid modification ---")

test_case.actual_status = 200

print(test_case.actual_status)
print(test_case.result)

print("\n--- Invalid modifications ---")

invalid_statuses = [
    -100,
    99,
    600,
    "200",
    None,
    True,
    200.0
]

for status in invalid_statuses:
    try:
        test_case.actual_status = status
    except (TypeError, ValueError) as error:
        print(
            f"Rejected {status!r}: "
            f"{type(error).__name__}: {error}"
        )

print("\n--- State preservation ---")

print(test_case.actual_status)
print(test_case.result)

assert test_case.actual_status == 200
assert test_case.result == "PASSED"

print("State preservation validation: PASSED")

print("\n--- Constructor validation ---")

try:
    invalid_test = TestCase("TC-002", 200, 999)
except ValueError as error:
    print(f"Constructor rejected invalid status: {error}")

print("\n--- Read-only property validation ---")

try:
    test_case.result = "FAILED"
except AttributeError as error:
    print(f"Modification rejected: {error}")

print("\n--- Final object state ---")
print(vars(test_case))


print("\n--- Automated boundary validation ---")

boundary_cases = [
    (99, ValueError),
    (100, None),
    (101, None),
    (350, None),
    (598, None),
    (599, None),
    (600, ValueError),
    ("200", TypeError),
    (200.0, TypeError),
    (True, TypeError),
    (False, TypeError),
    (None, TypeError)
]

passed = 0

for status, expected_error in boundary_cases:
    test = TestCase("BOUNDARY-TEST", 200, 200)

    try:
        test.actual_status = status

    except (TypeError, ValueError) as error:
        assert type(error) is expected_error
        assert test.actual_status == 200

    else:
        assert expected_error is None
        assert test.actual_status == status

    passed += 1
    print(f"PASSED: {status!r}")

print("\n--- Regression summary ---")
print(f"Total cases: {len(boundary_cases)}")
print(f"Passed: {passed}")

assert passed == len(boundary_cases)