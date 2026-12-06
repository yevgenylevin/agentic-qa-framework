from abc import ABC, abstractmethod

from .models import TestResult, TestStatus

from .clients import (
    APIClientProtocol,
    UIClientProtocol
)

from .validators import (
    StatusValidator,
    TitleValidator,
    PerformanceValidator
)


class BaseTestCase(ABC):
    def __init__(self, test_id: str):
        if not isinstance(test_id, str):
            raise TypeError("Test ID must be a string")

        if not test_id.strip():
            raise ValueError("Test ID cannot be empty")

        self.test_id = test_id

    @abstractmethod
    def execute(self) -> TestResult:
        pass

    def _create_result(
        self,
        passed: bool,
        message: str
    ) -> TestResult:
        return TestResult(
            self.test_id,
            TestStatus.PASSED if passed else TestStatus.FAILED,
            message
        )

    def _create_error(
        self,
        error: Exception
    ) -> TestResult:
        return TestResult(
            self.test_id,
            TestStatus.ERROR,
            f"{type(error).__name__}: {error}"
        )

class APITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        endpoint: str,
        expected_status: int,
        client: APIClientProtocol,
        validator: StatusValidator
    ):
        super().__init__(test_id)

        self.endpoint = endpoint
        self.expected_status = expected_status
        self.client = client
        self.validator = validator

    def execute(self) -> TestResult:
        try:
            response = self.client.get(self.endpoint)

        except (ConnectionError, TimeoutError) as error:
            return self._create_error(error)

        actual_status = response["status_code"]

        passed = self.validator.validate(
            self.expected_status,
            actual_status
        )

        return self._create_result(
            passed,
            f"Expected status: {self.expected_status}, "
            f"actual status: {actual_status}"
        )

class UITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        page: str,
        expected_title: str,
        client: UIClientProtocol,
        validator: TitleValidator
    ):
        super().__init__(test_id)

        self.page = page
        self.expected_title = expected_title
        self.client = client
        self.validator = validator

    def execute(self) -> TestResult:
        try:
            actual_title = self.client.get_title(self.page)

        except (ConnectionError, TimeoutError) as error:
            return self._create_error(error)

        passed = self.validator.validate(
            self.expected_title,
            actual_title
        )

        return self._create_result(
            passed,
            f"Expected title: {self.expected_title}, "
            f"actual title: {actual_title}"
        )

class PerformanceTestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        endpoint: str,
        max_response_time: float,
        client: APIClientProtocol,
        validator: PerformanceValidator
    ):
        super().__init__(test_id)

        self.endpoint = endpoint
        self.max_response_time = max_response_time
        self.client = client
        self.validator = validator

    def execute(self) -> TestResult:
        try:
            response = self.client.get(self.endpoint)

        except (ConnectionError, TimeoutError) as error:
            return self._create_error(error)

        actual_time = response["response_time"]

        passed = self.validator.validate(
            self.max_response_time,
            actual_time
        )

        return self._create_result(
            passed,
            f"Maximum: {self.max_response_time}s, "
            f"actual: {actual_time}s"
        )

if __name__ == "__main__":
    from .clients import (
        SimulatedAPIClient,
        SimulatedUIClient
    )

    api_client = SimulatedAPIClient({
        "/users": {
            "status_code": 200,
            "response_time": 0.45
        },
        "/admin": {
            "status_code": 403,
            "response_time": 1.25
        }
    })

    ui_client = SimulatedUIClient({
        "/login": "Login",
        "/dashboard": "Dashboard"
    })

    status_validator = StatusValidator()
    title_validator = TitleValidator()
    performance_validator = PerformanceValidator()

    test_cases = [
        APITestCase(
            "API-001", "/users", 200,
            api_client, status_validator
        ),
        APITestCase(
            "API-002", "/admin", 200,
            api_client, status_validator
        ),
        APITestCase(
            "API-003", "/missing", 200,
            api_client, status_validator
        ),
        UITestCase(
            "UI-001", "/login", "Login",
            ui_client, title_validator
        ),
        UITestCase(
            "UI-002", "/dashboard", "Login",
            ui_client, title_validator
        ),
        UITestCase(
            "UI-003", "/missing", "Login",
            ui_client, title_validator
        ),
        PerformanceTestCase(
            "PERF-001", "/users", 1.0,
            api_client, performance_validator
        ),
        PerformanceTestCase(
            "PERF-002", "/admin", 1.0,
            api_client, performance_validator
        ),
        PerformanceTestCase(
            "PERF-003", "/missing", 1.0,
            api_client, performance_validator
        )
    ]

    print("--- Test case integration ---")

    results = []

    for test in test_cases:
        result = test.execute()
        results.append(result)

        print(
            f"{result.test_id} | "
            f"{result.status.value} | "
            f"{result.message}"
        )

    print("\n--- Result type verification ---")

    assert all(
        isinstance(result, TestResult)
        for result in results
    )

    print("Result type verification: PASSED")

    print("\n--- Verdict regression ---")

    expected_statuses = [
        TestStatus.PASSED,
        TestStatus.FAILED,
        TestStatus.ERROR
    ] * 3

    actual_statuses = [
        result.status
        for result in results
    ]

    assert actual_statuses == expected_statuses

    print("Verdict regression: PASSED")
    print(f"Verified cases: {len(results)}")