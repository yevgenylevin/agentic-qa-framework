import os

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.file_handling.unified_configuration_loader import (
    load_unified_configuration,
)

from exercises.file_handling.yaml_configuration_loader import (
    BASE_CONFIG_PATH,
    read_configuration_file,
)


def display_configuration(
    title: str,
    configuration: dict,
) -> None:

    print(f"\n--- {title} ---")

    print(
        f"Environment: "
        f"{configuration['environment']}"
    )

    print(
        f"Browser: "
        f"{configuration['browser']['name']}"
    )

    print(
        f"Headless: "
        f"{configuration['browser']['headless']}"
    )

    print(
        f"Browser timeout: "
        f"{configuration['browser']['timeout']}"
    )

    print(
        f"Retries: "
        f"{configuration['execution']['retries']}"
    )

    print(
        f"Parallel: "
        f"{configuration['execution']['parallel']}"
    )


def main() -> None:

    environment_before = dict(os.environ)

    process_environment = {
        "QA_BROWSER": "webkit",
        "QA_TIMEOUT": "120",
        "QA_RETRIES": "0",
        "QA_API_TOKEN": "dummy-process-token",
    }

    runtime_overrides = {
        "browser": {
            "name": "chromium",
            "timeout": 90000,
            "headless": True,
        },
        "execution": {
            "retries": 3,
        },
    }

    original_process = deepcopy(
        process_environment
    )

    original_runtime = deepcopy(
        runtime_overrides
    )

    with TemporaryDirectory() as directory:

        env_path = Path(directory) / ".env"

        # Layer 1: Base YAML

        base = read_configuration_file(
            BASE_CONFIG_PATH
        )

        display_configuration(
            "Base YAML",
            base,
        )

        # Layer 2: Environment YAML

        configuration = load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment={},
        )

        display_configuration(
            "Environment YAML",
            configuration,
        )

        # Layer 3: Local dotenv

        env_path.write_text(
            "QA_BROWSER=firefox\n"
            "QA_TIMEOUT=60\n"
            "QA_HEADLESS=false\n"
            "QA_RETRIES=4\n"
            "QA_API_TOKEN=dummy-file-token\n",
            encoding="utf-8",
        )

        original_file = env_path.read_bytes()

        configuration = load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment={},
        )

        display_configuration(
            "Dotenv Overrides",
            configuration,
        )

        # Layer 4: Process environment

        configuration = load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment=process_environment,
        )

        display_configuration(
            "Process Environment Overrides",
            configuration,
        )

        # Layer 5: Runtime overrides

        configuration = load_unified_configuration(
            "staging",
            env_path=env_path,
            process_environment=process_environment,
            runtime_overrides=runtime_overrides,
        )

        display_configuration(
            "Runtime Overrides",
            configuration,
        )

        print("\n--- Isolation Verification ---")

        print(
            f"Process environment unchanged: "
            f"{environment_before == dict(os.environ)}"
        )

        print(
            f"Injected environment unchanged: "
            f"{process_environment == original_process}"
        )

        print(
            f"Runtime overrides unchanged: "
            f"{runtime_overrides == original_runtime}"
        )

        print(
            f"Dotenv file unchanged: "
            f"{env_path.read_bytes() == original_file}"
        )

        print(
            f"Secrets excluded: "
            f"{'dummy-file-token' not in repr(configuration) and 'dummy-process-token' not in repr(configuration)}"
        )

        print(
            f"Temporary file exists: "
            f"{env_path.exists()}"
        )

    print(
        f"Temporary file cleaned up: "
        f"{not env_path.exists()}"
    )


if __name__ == "__main__":
    main()