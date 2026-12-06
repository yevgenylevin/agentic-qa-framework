api_response = {
    "status_code": None,
    "response_time": 0.8
}

try:
    status_code = int(api_response["status_code"])
    response_time = float(api_response["response_time"])

    print(f"Status code: {status_code}")
    print(f"Response time: {response_time}")

except KeyError as error:
    print(f"Missing mandatory field: {error}")

except ValueError as error:
    print(f"Invalid value: {error}")

except TypeError as error:
    print(f"Invalid data type: {error}")

print("Execution completed")