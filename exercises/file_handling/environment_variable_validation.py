import os


def inspect_variable(name: str) -> None:
    value = os.getenv(name)

    print(f"Variable: {name}")
    print(f"Exists: {name in os.environ}")
    print(f"Is None: {value is None}")
    print(f"Boolean value: {bool(value)}")
    print(f"Non-blank value: {bool(value and value.strip())}")
    print()


if __name__ == "__main__":
    print("--- Missing Variable ---")
    os.environ.pop("QA_API_TOKEN", None)
    inspect_variable("QA_API_TOKEN")

    print("--- Empty Variable ---")
    os.environ["QA_API_TOKEN"] = ""
    inspect_variable("QA_API_TOKEN")

    print("--- Whitespace Variable ---")
    os.environ["QA_API_TOKEN"] = "   "
    inspect_variable("QA_API_TOKEN")

    print("--- Valid Variable ---")
    os.environ["QA_API_TOKEN"] = "dummy-training-token"
    inspect_variable("QA_API_TOKEN")