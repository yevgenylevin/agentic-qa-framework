
import json


test_result = {
    "test_id": "TC-001",
    "test_name": "API availability",
    "expected_status": 200,
    "actual_status": 200,
    "response_time": 0.85,
    "passed": True,
    "error": None
}

serialized_result = json.dumps(test_result)

print("--- Original Python Object ---")
print(test_result)
print(type(test_result))

print("\n--- Serialized JSON ---")
print(serialized_result)
print(type(serialized_result))

deserialized_result = json.loads(serialized_result)

print("\n--- Deserialized Python Object ---")
print(deserialized_result)
print(type(deserialized_result))

print("\n--- Validation ---")
print("Values are equal:", test_result == deserialized_result)
print("Same object:", test_result is deserialized_result)
