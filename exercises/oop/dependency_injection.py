class APIClient:
    def get(self, endpoint: str) -> dict:
        print(f"APIClient: GET {endpoint}")

        return {
            "status_code": 200,
            "response_time": 0.75
        }


class StatusValidator:
    def validate(
        self,
        expected: int,
        actual: int
    ) -> bool:
        return expected == actual


class APITestCase:
    def __init__(
        self,
        test_id: str,
        endpoint: str,
        expected_status: int,
        client: APIClient,
        validator: StatusValidator
    ):
        self.test_id = test_id
        self.endpoint = endpoint
        self.expected_status = expected_status

        self.client = client
        self.validator = validator

    def execute(self) -> str:
        response = self.client.get(self.endpoint)

        passed = self.validator.validate(
            self.expected_status,
            response["status_code"]
        )

        return "PASSED" if passed else "FAILED"

client = APIClient()
validator = StatusValidator()

test_case_1 = APITestCase(
    "API-001",
    "/users",
    200,
    client,
    validator
)

test_case_2 = APITestCase(
    "API-002",
    "/users",
    404,
    client,
    validator
)

print("--- Standard dependency execution ---")

print(test_case_1.execute())
print(test_case_2.execute())

print("\n--- Dependency identity ---")

print(test_case_1.client is client)
print(test_case_2.client is client)

print(test_case_1.client is test_case_2.client)
print(test_case_1.validator is test_case_2.validator)

class FakeAPIClient:
    def __init__(self, status_code: int):
        self.status_code = status_code

    def get(self, endpoint: str) -> dict:
        print(f"FakeAPIClient: GET {endpoint}")

        return {
            "status_code": self.status_code,
            "response_time": 0.01
        }


print("\n--- Fake dependency execution ---")

fake_client = FakeAPIClient(503)

fake_test = APITestCase(
    "API-003",
    "/users",
    503,
    fake_client,
    validator
)

print(fake_test.execute())

print(isinstance(fake_client, APIClient))

print("\n--- Data-driven dependency validation ---")

scenarios = [
    (200, 200, "PASSED"),
    (200, 404, "FAILED"),
    (404, 404, "PASSED"),
    (200, 500, "FAILED"),
    (503, 503, "PASSED"),
    (200, 503, "FAILED")
]

passed = 0

for expected, actual, expected_result in scenarios:
    test = APITestCase(
        "SCENARIO",
        "/users",
        expected,
        FakeAPIClient(actual),
        validator
    )

    result = test.execute()

    assert result == expected_result

    passed += 1

    print(
        f"Expected status: {expected} | "
        f"Actual status: {actual} | "
        f"Verdict: {result} | "
        f"Validation: PASSED"
    )

print("\n--- Regression summary ---")
print(f"Total scenarios: {len(scenarios)}")
print(f"Passed: {passed}")

assert passed == len(scenarios)