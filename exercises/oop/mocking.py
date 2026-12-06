from unittest.mock import Mock


class APIClient:
    def get(self, endpoint: str) -> dict:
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

print("--- Mock dependency execution ---")

mock_client = Mock(spec=APIClient)

mock_client.get.return_value = {
    "status_code": 200,
    "response_time": 0.01
}

validator = StatusValidator()

test_case = APITestCase(
    "API-001",
    "/users",
    200,
    mock_client,
    validator
)

result = test_case.execute()

print(result)

assert result == "PASSED"

print("\n--- Interaction verification ---")

print(mock_client.get.call_count)
print(mock_client.get.call_args)

mock_client.get.assert_called_once()

mock_client.get.assert_called_once_with("/users")

print("Interaction verification: PASSED")

print("\n--- Sequential response simulation ---")

mock_client.reset_mock()

mock_client.get.side_effect = [
    {"status_code": 503},
    {"status_code": 200},
    {"status_code": 404}
]

print(test_case.execute())
print(test_case.execute())
print(test_case.execute())

print(mock_client.get.call_count)
print(mock_client.get.call_args_list)

assert mock_client.get.call_count == 3

print("\n--- Connection failure simulation ---")

mock_client.reset_mock()

mock_client.get.side_effect = ConnectionError(
    "Service unavailable"
)

try:
    test_case.execute()

except ConnectionError as error:
    print(f"Connection failure: {error}")

print(mock_client.get.call_count)

mock_client.get.assert_called_once_with("/users")

print("\n--- Mock specification validation ---")

try:
    mock_client.post("/users")

except AttributeError as error:
    print(f"Unsupported method: {error}")

print("\n--- Mock type inspection ---")

print(type(mock_client))
print(isinstance(mock_client, APIClient))
