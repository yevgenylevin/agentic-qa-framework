class TestCase:
    pass


test_case_1 = TestCase()
test_case_2 = TestCase()

print(type(test_case_1))
print(type(test_case_2))

print(test_case_1)
print(test_case_2)

print(test_case_1 == test_case_2)
print(test_case_1 is test_case_2)

print(isinstance(test_case_1, TestCase))