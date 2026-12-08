from pathlib import Path

import yaml


BASE_DIR = Path(__file__).resolve().parent

CONFIG_PATH = BASE_DIR / "config" / "qa_config.yaml"
OUTPUT_PATH = BASE_DIR / "generated" / "qa_config_export.yaml"


def load_configuration(file_path: Path) -> dict:
    with file_path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def save_configuration(
    configuration: dict,
    file_path: Path
) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump(
            configuration,
            file,
            sort_keys=False,
            default_flow_style=False,
            allow_unicode=True
        )


def main() -> None:
    configuration = load_configuration(CONFIG_PATH)

    print("--- Configuration File ---")
    print(CONFIG_PATH)

    print("\n--- Project Configuration ---")
    print(f"Project: {configuration['project']['name']}")
    print(f"Version: {configuration['project']['version']}")
    print(f"Environment: {configuration['environment']}")

    print("\n--- Browser Configuration ---")
    print(f"Browser: {configuration['browser']['name']}")
    print(f"Headless: {configuration['browser']['headless']}")
    print(f"Timeout: {configuration['browser']['timeout']}")

    print("\n--- Execution Configuration ---")
    print(f"Retries: {configuration['execution']['retries']}")
    print(f"Parallel: {configuration['execution']['parallel']}")
    print(f"Max workers: {configuration['execution']['max_workers']}")

    print("\n--- Reporting Configuration ---")

    for report_format in configuration["reporting"]["formats"]:
        print(f"Report format: {report_format}")

    print("\n--- YAML Serialization ---")

    save_configuration(configuration, OUTPUT_PATH)

    print(f"Exported configuration: {OUTPUT_PATH}")

    restored_configuration = load_configuration(OUTPUT_PATH)

    print("\n--- Round-Trip Verification ---")

    print(
        f"Content equality: "
        f"{configuration == restored_configuration}"
    )

    print(
        f"Object identity: "
        f"{configuration is restored_configuration}"
    )

    assert configuration == restored_configuration, (
        "YAML round-trip verification failed"
    )

    print("Round-trip verification: PASSED")


if __name__ == "__main__":
    main()