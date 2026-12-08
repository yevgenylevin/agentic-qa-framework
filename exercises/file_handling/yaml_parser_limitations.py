import yaml


SCENARIOS = {
    "Valid mapping": """
environment: staging
timeout: 30
""",

    "Empty document": "",

    "Comment-only document": """
# Configuration is not defined
""",

    "Root list": """
- chromium
- firefox
- webkit
""",

    "Root string": "staging",

    "Root integer": "123",

    "Root boolean": "true",

    "Duplicate keys": """
environment: staging
environment: production
""",

    "Invalid indentation": """
browser:
  name: chromium
 headless: true
""",

    "Unclosed sequence": """
browsers: [chromium, firefox
""",

    "Invalid business values": """
environment: unknown
timeout: -100
headless: "yes"
""",

    "Unsupported tag": """
value: !unsupported example
"""
}


def main() -> None:
    print("--- YAML Parser Limitations ---")

    for index, (name, content) in enumerate(
        SCENARIOS.items(),
        start=1
    ):
        print(f"\n--- Scenario {index}: {name} ---")

        try:
            result = yaml.safe_load(content)

            print("Parsing: PASSED")
            print(f"Result: {result}")
            print(f"Result type: {type(result).__name__}")

        except yaml.YAMLError as error:
            print("Parsing: FAILED")
            print(f"Exception: {type(error).__name__}")
            print(f"Details: {error}")


if __name__ == "__main__":
    main()