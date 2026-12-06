class InvalidStatusCodeError(Exception):
    pass


class InvalidResponseTimeError(Exception):
    pass


def validate_status_code(status_code):
    if isinstance(status_code, bool) or not isinstance(status_code, int):
        raise InvalidStatusCodeError("Status code must be an integer")

    if status_code < 100 or status_code > 599:
        raise InvalidStatusCodeError("Status code must be between 100 and 599")

    return True


def validate_response_time(response_time):
    if isinstance(response_time, bool) or not isinstance(response_time, (int, float)):
        raise InvalidResponseTimeError("Response time must be an integer or float")

    if response_time < 0:
        raise InvalidResponseTimeError("Response time cannot be negative")

    return True


response_times = [0.8, 0, -1, "0.8", None, True]

for response_time in response_times:
    try:
        result = validate_response_time(response_time)
        print(f"{response_time!r}: Validation result: {result}")
    except InvalidResponseTimeError as error:
        print(f"{response_time!r}: Validation error: {error}")

status_codes = [200, 404, 99, 100, 599, 600, "200", None, True]

for status_code in status_codes:
    try:
        result = validate_status_code(status_code)
        print(f"{status_code!r}: Validation result: {result}")
    except InvalidStatusCodeError as error:
        print(f"{status_code!r}: Validation error: {error}")
