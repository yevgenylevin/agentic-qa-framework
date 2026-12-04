test_name = "Login API test"
expected_status = 200
actual_status = 200
response_time = 0.85
max_response_time = 1.0
performance_passed = response_time <= max_response_time
test_passed = expected_status == actual_status
error_message = None
overall_result = performance_passed and test_passed

print(test_name)
print(expected_status)
print(actual_status)
print(response_time)
print(test_passed)
print(error_message)
print(performance_passed)
print(f"Response time: {response_time}")
print(f"Overall test result: {overall_result}")
print(type(test_name))
print(type(expected_status))
print(type(response_time))
print(type(test_passed))
print(type(error_message))