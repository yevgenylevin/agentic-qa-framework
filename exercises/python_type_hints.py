def validate_status(
    expected_status: int,
    actual_status: int
) -> bool:
    return expected_status == actual_status


print(validate_status(200, 200))
print(validate_status(200, 404))
print(validate_status("200", "200"))
print(validate_status(200, "200"))