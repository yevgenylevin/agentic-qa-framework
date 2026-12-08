from copy import copy, deepcopy

from yaml_file_operations import (
    CONFIG_PATH,
    load_configuration
)


def main() -> None:
    configuration = load_configuration(CONFIG_PATH)

    print("--- Original Configuration ---")
    print(f"Browser: {configuration['browser']['name']}")

    shallow_configuration = copy(configuration)

    shallow_configuration["browser"]["name"] = "firefox"

    print("\n--- Shallow Copy ---")
    print(f"Original: {configuration['browser']['name']}")
    print(f"Modified: {shallow_configuration['browser']['name']}")

    print(
        f"Root identity: "
        f"{configuration is shallow_configuration}"
    )

    print(
        f"Nested identity: "
        f"{configuration['browser'] is shallow_configuration['browser']}"
    )

    configuration = load_configuration(CONFIG_PATH)

    original_file_content = CONFIG_PATH.read_bytes()
    original_snapshot = deepcopy(configuration)

    deep_configuration = deepcopy(configuration)

    deep_configuration["browser"]["name"] = "webkit"

    print("\n--- Deep Copy ---")
    print(f"Original: {configuration['browser']['name']}")
    print(f"Modified: {deep_configuration['browser']['name']}")

    print(
        f"Root identity: "
        f"{configuration is deep_configuration}"
    )

    print(
        f"Nested identity: "
        f"{configuration['browser'] is deep_configuration['browser']}"
    )

    print("\n--- Automated Isolation Verification ---")

    assert configuration == original_snapshot, (
        "Original configuration was modified"
    )

    assert deep_configuration["browser"]["name"] == "webkit", (
        "Browser override was not applied"
    )

    assert configuration["browser"] is not deep_configuration["browser"], (
        "Nested configuration objects are shared"
    )

    assert CONFIG_PATH.read_bytes() == original_file_content, (
        "Original YAML file was modified"
    )

    assert load_configuration(CONFIG_PATH) == original_snapshot, (
        "Persisted configuration differs from the original"
    )

    print("Original configuration preservation: PASSED")
    print("Browser override verification: PASSED")
    print("Nested object isolation: PASSED")
    print("Original file preservation: PASSED")
    print("Persisted configuration verification: PASSED")

    print("\nAll isolation checks: PASSED")


if __name__ == "__main__":
    main()