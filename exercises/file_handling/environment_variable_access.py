import os


print("--- Optional Environment Variables ---")

browser = os.getenv("QA_BROWSER", "chromium")
log_level = os.getenv("QA_LOG_LEVEL", "INFO")

print(f"Browser: {browser}")
print(f"Log level: {log_level}")


print("\n--- Mandatory Environment Variables ---")

try:
    environment = os.environ["QA_ENVIRONMENT"]
    print(f"Environment: {environment}")
except KeyError as error:
    print(f"Missing mandatory variable: {error}")


print("\n--- Missing Mandatory Variable ---")

try:
    api_token = os.environ["QA_API_TOKEN"]
    print("API token is configured")
except KeyError as error:
    print(f"Missing mandatory variable: {error}")


print("\n--- Environment Membership ---")

print(f"QA_BROWSER exists: {'QA_BROWSER' in os.environ}")
print(f"QA_API_TOKEN exists: {'QA_API_TOKEN' in os.environ}")