max_response_time = 0.5


def check_performance(actual_response_time):
    max_response_time = 2.0

    print(f"Inside function: {max_response_time}")

    return actual_response_time <= max_response_time


result = check_performance(1.5)

print(f"Outside function: {max_response_time}")
print(f"Validation result: {result}")