import os


environment = os.getenv("QA_ENVIRONMENT")
browser = os.getenv("QA_BROWSER")
timeout = os.getenv("QA_TIMEOUT")
missing_variable = os.getenv("QA_NONEXISTENT_VARIABLE")


print("--- Environment Configuration ---")

print(f"Environment: {environment}")
print(f"Browser: {browser}")
print(f"Timeout: {timeout}")
print(f"Missing variable: {missing_variable}")


print("\n--- Data Types ---")

print(f"Environment type: {type(environment).__name__}")
print(f"Browser type: {type(browser).__name__}")
print(f"Timeout type: {type(timeout).__name__}")
print(f"Missing variable type: {type(missing_variable).__name__}")