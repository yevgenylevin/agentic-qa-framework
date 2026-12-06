from unittest.mock import Mock


class APIClient:
    def get(self, endpoint: str) -> dict:
        return {
            "status_code": 200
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

    def execute(self) -> dict:
        try:
            response = self.client.get(self.endpoint)

            actual_status = response["status_code"]

            passed = self.validator.validate(
                self.expected_status,
                actual_status
            )

        except (ConnectionError, TimeoutError) as error:
            return {
                "test_id": self.test_id,
                "result": "ERROR",
                "error_type": type(error).__name__,
                "message": str(error)
            }

        return {
            "test_id": self.test_id,
            "result": "PASSED" if passed else "FAILED",
            "expected_status": self.expected_status,
            "actual_status": actual_status
        }

print("--- Resilient execution validation ---")

scenarios = [
    (
        "TC-001",
        {"status_code": 200},
        "PASSED"
    ),
    (
        "TC-002",
        {"status_code": 404},
        "FAILED"
    ),
    (
        "TC-003",
        ConnectionError("Service unavailable"),
        "ERROR"
    ),
    (
        "TC-004",
        TimeoutError("Request timed out"),
        "ERROR"
    ),
    (
        "TC-005",
        {"status_code": 500},
        "FAILED"
    )
]

validator = StatusValidator()

summary = {
    "PASSED": 0,
    "FAILED": 0,
    "ERROR": 0
}

verified = 0

for test_id, response, expected_result in scenarios:
    mock_client = Mock(spec=APIClient)

    if isinstance(response, Exception):
        mock_client.get.side_effect = response
    else:
        mock_client.get.return_value = response

    test_case = APITestCase(
        test_id,
        "/users",
        200,
        mock_client,
        validator
    )

    result = test_case.execute()

    assert result["result"] == expected_result

    mock_client.get.assert_called_once_with("/users")

    if isinstance(response, Exception):
        assert result["error_type"] == type(response).__name__
        assert result["message"] == str(response)
    else:
        assert result["actual_status"] == response["status_code"]

    summary[result["result"]] += 1
    verified += 1

    print(result)

print("\n--- Execution summary ---")

print(summary)

print("\n--- Regression summary ---")

print(f"Verified scenarios: {verified}/{len(scenarios)}")

assert verified == len(scenarios)

print("\n--- Unexpected response structure ---")

broken_client = Mock(spec=APIClient)

broken_client.get.return_value = {
    "response_time": 0.75
}

broken_test = APITestCase(
    "BROKEN-001",
    "/users",
    200,
    broken_client,
    validator
)

try:
    broken_test.execute()

except KeyError as error:
    print(f"Unexpected error propagated: {error}")
