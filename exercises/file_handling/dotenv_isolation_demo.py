import os
from pathlib import Path

from dotenv import dotenv_values


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    env_file = project_root / ".env"

    os.environ["QA_BROWSER"] = "webkit"

    environment_before = dict(os.environ)

    configuration = dotenv_values(
        dotenv_path=env_file,
        interpolate=False,
    )

    print("--- File Configuration ---")

    print(f"Browser: {configuration.get('QA_BROWSER')}")
    print(f"Timeout: {configuration.get('QA_TIMEOUT')}")
    print(
        f"Token configured: "
        f"{bool(configuration.get('QA_API_TOKEN'))}"
    )

    print("\n--- Process Environment ---")

    print(f"Browser: {os.getenv('QA_BROWSER')}")
    print(f"Timeout: {os.getenv('QA_TIMEOUT')}")

    print("\n--- Isolation Verification ---")

    print(
        f"Environment unchanged: "
        f"{environment_before == dict(os.environ)}"
    )

    configuration["QA_BROWSER"] = "chromium"

    print("\n--- Dictionary Modification ---")

    print(
        f"Dictionary browser: "
        f"{configuration['QA_BROWSER']}"
    )

    print(f"Environment browser: {os.getenv('QA_BROWSER')}")

    fresh_configuration = dotenv_values(
        dotenv_path=env_file,
        interpolate=False,
    )

    print(
        f"Original file browser: "
        f"{fresh_configuration.get('QA_BROWSER')}"
    )

    print(
        f"Environment still unchanged: "
        f"{environment_before == dict(os.environ)}"
    )


if __name__ == "__main__":
    main()