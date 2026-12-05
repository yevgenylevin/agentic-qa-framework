def validate_status(expected_status, actual_status):
    return expected_status == actual_status

def validate_response_time(max_response_time, actual_response_time):
    return actual_response_time <= max_response_time

def validate_api_response(
    expected_status,
    actual_status,
    max_response_time,
    actual_response_time
):
    status_passed = validate_status(expected_status, actual_status)

    performance_passed = validate_response_time(
        max_response_time, actual_response_time
    )

    return status_passed and performance_passed

def validate_api_response_detailed(
    expected_status,
    actual_status,
    max_response_time,
    actual_response_time
):
    status_passed = validate_status(
        expected_status, actual_status
    )

    performance_passed = validate_response_time(
        max_response_time, actual_response_time
    )

    return {
        "status_passed": status_passed,
        "performance_passed": performance_passed,
        "overall_passed": status_passed and performance_passed
    }

def validate_performance(actual_response_time, max_response_time=1.0):
    return actual_response_time <= max_response_time

TC005 = validate_performance(0.85)
TC006 = validate_performance(1.25)
TC007 = validate_performance(1.00)
TC008 = validate_performance(
    actual_response_time=1.50,
    max_response_time=2.00
)
TC009 = validate_performance(
    actual_response_time=2.50,
    max_response_time=2.00
)

print(f"TC-005 result: {TC005}")
print(f"TC-006 result: {TC006}")
print(f"TC-007 result: {TC007}")
print(f"TC-008 result: {TC008}")
print(f"TC-009 result: {TC009}")