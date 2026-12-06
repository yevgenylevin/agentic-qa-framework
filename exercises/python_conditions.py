expected_status = 200
actual_status = 401

if actual_status == expected_status:
    print("Test passed")
elif actual_status == 404:
    print("Test failed: Resource not found")
elif actual_status == 500:
    print("Test failed: Internal server error")
elif actual_status == 401:
    print("Test failed: Unauthorized")
else:
    print("Test failed: Unexpected status code")