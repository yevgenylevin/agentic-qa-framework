status_code = 200.5

def validate_status_code(status_code):
    if not isinstance(status_code, int):
        raise TypeError("Status code must be an integer")

    if status_code < 100 or status_code > 599:
        raise ValueError("Status code must be between 100 and 599")

    return True


try:
    result = validate_status_code(status_code)
    print(f"Validation result: {result}")

except TypeError as error:
    print(f"Data type error: {error}")

except ValueError as error:
    print(f"Validation error: {error}")

print("Execution completed")