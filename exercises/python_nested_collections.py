api_response = {
    "status_code": 200,
    "response_time": 0.85,
    "user": {
        "id": 123,
        "username": "admin",
        "active": True,
        "permissions": ["read", "write", "delete"]
    }
}

print(api_response["status_code"])
print(api_response["user"]["username"])
print(api_response["user"]["permissions"])
print(api_response["user"]["permissions"][0])

http_status_passed = api_response["status_code"] == 200
response_time_passed = api_response["response_time"] <= 1.0
username_passed = api_response["user"]["username"] == "admin"
active_passed = api_response["user"]["active"] is True
write_permission_passed = "write" in api_response["user"]["permissions"]
execute_permission_passed = "execute" in api_response["user"]["permissions"]

print(f"HTTP status equals 200: {http_status_passed}")
print(f"Response time does not exceed 1.0: {response_time_passed}")
print(f"Username equals admin: {username_passed}")
print(f"User is active: {active_passed}")
print(f"User has write permission: {write_permission_passed}")
print(f"User has execute permission: {execute_permission_passed}")

api_response["user"]["permissions"].append("execute")
execute_permission_passed = "execute" in api_response["user"]["permissions"]
print(f"User has execute permission after update: {execute_permission_passed}")

api_response["user"]["permissions"].remove("delete")

print(api_response)
print(f"Total permissions: {len(api_response['user']['permissions'])}")
