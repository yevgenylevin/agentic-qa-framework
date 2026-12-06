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
        expected_status: int
    ):
        self.test_id = test_id
        self.endpoint = endpoint
        self.expected_status = expected_status

        self.client = APIClient()
        self.validator = StatusValidator()

    def execute(self) -> str:
        response = self.client.get(self.endpoint)

        passed = self.validator.validate(
            self.expected_status,
            response["status_code"]
        )

        return "PASSED" if passed else "FAILED"

test_case_1 = APITestCase(
    "API-001",
    "/users",
    200
)

test_case_2 = APITestCase(
    "API-002",
    "/users",
    404
)

print("--- Test execution ---")

print(f"{test_case_1.test_id}: {test_case_1.execute()}")
print(f"{test_case_2.test_id}: {test_case_2.execute()}")

print("\n--- Component inspection ---")

print(type(test_case_1.client).__name__)
print(type(test_case_1.validator).__name__)

print("\n--- Inheritance inspection ---")

print(isinstance(test_case_1, APIClient))
print(isinstance(test_case_1, StatusValidator))

print("\n--- Component isolation ---")

print(test_case_1.client is test_case_2.client)
print(test_case_1.validator is test_case_2.validator)

print("\n--- Independent client validation ---")

client = APIClient()

response = client.get("/health")

assert response["status_code"] == 200
assert response["response_time"] == 0.75

print("API client validation: PASSED")

print("\n--- Independent validator validation ---")

validator = StatusValidator()

assert validator.validate(200, 200) is True
assert validator.validate(200, 404) is False
assert validator.validate(500, 500) is True

print("Status validator validation: PASSED")