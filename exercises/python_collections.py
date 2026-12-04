expected_status_codes = [200, 201, 204]

print(expected_status_codes)
print(expected_status_codes[0])
print(expected_status_codes[1])
print(expected_status_codes[-1])
print(len(expected_status_codes))

expected_status_codes.append(202)
print(expected_status_codes)

expected_status_codes.remove(201)
print(expected_status_codes)

actual_status = 404
status_passed = actual_status in expected_status_codes

print(f"Status validation: {status_passed}")

supported_browsers = ["chromium", "firefox", "webkit"]
supported_browsers.append("edge")
supported_browsers.remove("webkit")
print(f"Supported browsers: {len(supported_browsers)}")
actual_browser = "firefox"
actual_browser_passed = actual_browser in supported_browsers

print(f"Browser exists: {actual_browser_passed}")

api_response = {
    "username": "admin",
    "status_code": 200,
    "authenticated": True,
    "response_time": 0.85,
    "error": None
}

test_case = {
    "id": "TC-001",
    "name": "Login API validation",
    "expected_status": 200,
    "actual_status": 401,
    "max_response_time": 1.0,
    "actual_response_time": 0.75
}

# Compare the expected and actual status using dictionary values
status_passed = test_case["expected_status"] == test_case["actual_status"]
if status_passed:
    print("Status validation: Passed")
else:
    print("Status validation: Failed")

# Validate the response time
response_time_passed = (
    test_case["actual_response_time"] <= test_case["max_response_time"]
)
if response_time_passed:
    print("Response time is within the acceptable limit.")
else:
    print("Response time exceeds the acceptable limit.")

test_case["passed"] = status_passed and response_time_passed

print(test_case)
print(f"Test {test_case['id']} passed: {test_case['passed']}")

print(api_response)
print(api_response["username"])
print(api_response["status_code"])
print(api_response["authenticated"])

api_response["response_time"] = 1.25

api_response["role"] = "administrator"

print(api_response)

print(api_response.keys())
print(api_response.values())
print(api_response.items())

print(api_response.get("session_id"))
print(api_response.get("session_id", "Not found"))

try:
    print(api_response["missing_key"])
except KeyError as error:
    print(f"KeyError: {error}")