
import json


test_configuration = {
    "environment": "staging",
    "timeout": 30,
    "retry_interval": 1.5,
    "headless": True,
    "proxy": None,
    "browsers": ["chromium", "firefox"],
    "resolution": (1920, 1080),
    "headers": {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
}

serialized = json.dumps(
    test_configuration,
    indent=4,
    sort_keys=True
)

print("--- Formatted JSON ---")
print(serialized)

restored = json.loads(serialized)

print("\n--- Data Type Comparison ---")

for key, original_value in test_configuration.items():
    restored_value = restored[key]

    print(
        f"{key:20} "
        f"{type(original_value).__name__:10} -> "
        f"{type(restored_value).__name__:10} "
        f"Equal: {original_value == restored_value}"
    )

print("\n--- Full Object Comparison ---")
print(test_configuration == restored)
