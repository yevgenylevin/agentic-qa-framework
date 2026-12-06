class TestCase:
    framework_name = "Agentic QA Framework"
    total_created = 0

    def __init__(self, test_id: str):
        self.test_id = test_id
        TestCase.total_created += 1


test_case_1 = TestCase("TC-001")
test_case_2 = TestCase("TC-002")

print("--- Initial attributes ---")

print(test_case_1.framework_name)
print(test_case_2.framework_name)

print(TestCase.total_created)
print(test_case_1.total_created)
print(test_case_2.total_created)

print("\n--- Class attribute modification ---")

TestCase.framework_name = "QA Framework v2"

print(test_case_1.framework_name)
print(test_case_2.framework_name)

print("\n--- Instance attribute shadowing ---")

test_case_1.framework_name = "Custom Framework"

print(TestCase.framework_name)
print(test_case_1.framework_name)
print(test_case_2.framework_name)

print("\n--- Instance inspection ---")

print(vars(test_case_1))
print(vars(test_case_2))

print("\n--- Shared mutable attributes ---")


class TestExecution:
    def __init__(self, test_id: str):
        self.test_id = test_id
        self.results = []

    def add_result(self, result: str) -> None:
        self.results.append(result)


execution_1 = TestExecution("TC-001")
execution_2 = TestExecution("TC-002")

execution_1.add_result("PASSED")
execution_2.add_result("FAILED")

print(execution_1.results)
print(execution_2.results)

print(execution_1.results is execution_2.results)

print("\n--- Regression validation ---")

assert execution_1.results == ["PASSED"]
assert execution_2.results == ["FAILED"]
assert execution_1.results is not execution_2.results

print("Test isolation validation: PASSED")

execution_1.add_result("ERROR")

assert execution_1.results == ["PASSED", "ERROR"]
assert execution_2.results == ["FAILED"]

print("Independent modification validation: PASSED")

execution_3 = TestExecution("TC-003")

assert execution_3.results == []

print("New instance isolation validation: PASSED")