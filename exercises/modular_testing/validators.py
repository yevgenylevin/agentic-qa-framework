def validate_status(expected: int, actual: int) -> bool:
    return expected == actual


def validate_response_time(maximum: float, actual: float) -> bool:
    return 0 <= actual <= maximum