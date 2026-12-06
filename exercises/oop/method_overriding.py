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

    def get_info(self) -> dict:
        info = super().get_info()

        info["test_type"] = "API"
        info["expected_status"] = self.expected_status
        info["actual_status"] = self.actual_status

        return info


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

    def get_info(self) -> dict:
        info = super().get_info()

        info["test_type"] = "UI"
        info["expected_title"] = self.expected_title
        info["actual_title"] = self.actual_title

        return info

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

print("--- Overridden methods ---")

print(api_test.get_info())
print(ui_test.get_info())

print("\n--- Explicit parent method execution ---")

print(BaseTestCase.get_info(api_test))
print(BaseTestCase.get_info(ui_test))

print("\n--- Method Resolution Order ---")

for cls in APITestCase.mro():
    print(cls.__name__)

print("\n--- UI Method Resolution Order ---")

for cls in UITestCase.mro():
    print(cls.__name__)

print("\n--- Root class inspection ---")

print(issubclass(BaseTestCase, object))
print(issubclass(APITestCase, object))
print(isinstance(api_test, object))

print("\n--- Missing parent initialization ---")


class BrokenAPITestCase(BaseTestCase):
    def __init__(self, expected_status: int):
        self.expected_status = expected_status


broken_test = BrokenAPITestCase(200)

print(vars(broken_test))

print(isinstance(broken_test, BaseTestCase))

try:
    print(broken_test.get_info())
except AttributeError as error:
    print(f"Initialization defect: {error}")