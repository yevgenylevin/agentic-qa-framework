import yaml


yaml_content = """
environment: staging
browser: chromium
headless: true
timeout: 30000
retry_interval: 1.5
proxy: null

supported_browsers:
  - chromium
  - firefox
  - webkit

api:
  base_url: https://api.example.com
  timeout: 10
  verify_ssl: true
"""

configuration = yaml.safe_load(yaml_content)

print("--- Parsed Configuration ---")
print(configuration)

print("\n--- Configuration Type ---")
print(type(configuration).__name__)

print("\n--- Individual Values and Types ---")

for key, value in configuration.items():
    print(f"{key}: {value} ({type(value).__name__})")

print("\n--- Nested Configuration ---")

print(f"API URL: {configuration['api']['base_url']}")
print(f"API timeout: {configuration['api']['timeout']}")
print(f"SSL verification: {configuration['api']['verify_ssl']}")

print("\n--- Supported Browsers ---")

for browser in configuration["supported_browsers"]:
    print(browser)