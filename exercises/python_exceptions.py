api_response = {
    "response_time": 0.8,
    "user_id": 12345
}

try:
    print(api_response["status_code"])
    print(api_response["user_id"])
except KeyError as error:
    print(f"Missing mandatory field: {error}")

print("Execution completed")