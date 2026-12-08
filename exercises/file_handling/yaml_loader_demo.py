from exercises.file_handling.yaml_configuration_loader import (
    load_configuration
)


def main() -> None:

    print("--- Unified Configuration Loader ---")

    for environment in [
        "development",
        "staging",
        "production"
    ]:

        configuration = load_configuration(environment)

        print(f"\n--- {environment.upper()} ---")
        print(f"Environment: {configuration['environment']}")
        print(f"Browser: {configuration['browser']['name']}")
        print(f"Headless: {configuration['browser']['headless']}")
        print(f"Timeout: {configuration['browser']['timeout']}")
        print(f"API URL: {configuration['api']['base_url']}")
        print(f"Retries: {configuration['execution']['retries']}")

    print("\n--- Runtime Overrides ---")

    runtime_overrides = {
        "browser": {
            "name": "firefox",
            "timeout": 10000
        },
        "execution": {
            "retries": 5
        }
    }

    configuration = load_configuration(
        environment="development",
        runtime_overrides=runtime_overrides
    )

    print(f"Environment: {configuration['environment']}")
    print(f"Browser: {configuration['browser']['name']}")
    print(f"Headless: {configuration['browser']['headless']}")
    print(f"Timeout: {configuration['browser']['timeout']}")
    print(f"Retries: {configuration['execution']['retries']}")

    assert configuration["environment"] == "development"
    assert configuration["browser"]["name"] == "firefox"
    assert configuration["browser"]["timeout"] == 10000
    assert configuration["browser"]["headless"] is False
    assert configuration["execution"]["retries"] == 5

    print("\nRuntime override verification: PASSED")

    original = load_configuration("development")

    assert original["browser"]["name"] == "chromium"
    assert original["browser"]["timeout"] == 60000
    assert original["execution"]["retries"] == 0

    print("Independent configuration loading: PASSED")

    print("\nUnified configuration loader: PASSED")


if __name__ == "__main__":
    main()