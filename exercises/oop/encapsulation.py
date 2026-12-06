class TestCase:
    def __init__(self, test_id: str):
        self.test_id = test_id
        self._expected_status = 200
        self.__actual_status = 404


test_case = TestCase("TC-001")

print("--- Public attribute ---")
print(test_case.test_id)

print("\n--- Non-public attribute ---")
print(test_case._expected_status)

print("\n--- Private attribute experiment ---")

try:
    print(test_case.__actual_status)
except AttributeError as error:
    print(f"AttributeError: {error}")

print("\n--- Object inspection ---")
print(vars(test_case))

print("\n--- Name mangling ---")
print(test_case._TestCase__actual_status)

print("\n--- Invalid attribute modification ---")

test_case._expected_status = -100
test_case._TestCase__actual_status = "invalid"

print(test_case._expected_status)
print(test_case._TestCase__actual_status)

print("\n--- Final object state ---")
print(vars(test_case))