class BaseTestCase:
    def __init__(self, test_id: str, test_name: str):
        self.test_id = test_id
        self.test_name = test_name

    def get_info(self) -> dict:
        return {
            "test_id": self.test_id,
            "test_name": self.test_name
        }


class APITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        test_name: str,
        expected_status: int,
        actual_status: int
    ):
        super().__init__(test_id, test_name)

        self.expected_status = expected_status
        self.actual_status = actual_status

    def validate_status(self) -> bool:
        return self.expected_status == self.actual_status


class UITestCase(BaseTestCase):
    def __init__(
        self,
        test_id: str,
        test_name: str,
        expected_title: str,
        actual_title: str
    ):
        super().__init__(test_id, test_name)

        self.expected_title = expected_title
        self.actual_title = actual_title

    def validate_title(self) -> bool:
        return self.expected_title == self.actual_title

api_test = APITestCase(
    "API-001",
    "Login API validation",
    200,
    200
)

ui_test = UITestCase(
    "UI-001",
    "Login page validation",
    "Dashboard",
    "Login"
)

print("--- API test ---")
print(api_test.get_info())
print(api_test.validate_status())

print("\n--- UI test ---")
print(ui_test.get_info())
print(ui_test.validate_title())

print("\n--- Instance inspection ---")
print(vars(api_test))
print(vars(ui_test))

print("\n--- Inheritance inspection ---")

print(isinstance(api_test, APITestCase))
print(isinstance(api_test, BaseTestCase))
print(isinstance(api_test, UITestCase))

print(issubclass(APITestCase, BaseTestCase))
print(issubclass(UITestCase, BaseTestCase))
print(issubclass(BaseTestCase, APITestCase))