import os
from pathlib import Path

from dotenv import load_dotenv


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    env_file = project_root / ".env"

    print("--- Before Loading ---")

    print(f"Environment: {os.getenv('QA_ENVIRONMENT')}")
    print(f"Browser: {os.getenv('QA_BROWSER')}")
    print(f"Timeout: {os.getenv('QA_TIMEOUT')}")
    print(f"Token configured: {bool(os.getenv('QA_API_TOKEN'))}")

    loaded = load_dotenv(
        dotenv_path=env_file,
        override=False,
    )

    print("\n--- Loading Result ---")

    print(f"Configuration file exists: {env_file.is_file()}")
    print(f"Dotenv loading result: {loaded}")

    print("\n--- After Loading ---")

    print(f"Environment: {os.getenv('QA_ENVIRONMENT')}")
    print(f"Browser: {os.getenv('QA_BROWSER')}")
    print(f"Timeout: {os.getenv('QA_TIMEOUT')}")
    print(f"Token configured: {bool(os.getenv('QA_API_TOKEN'))}")


if __name__ == "__main__":
    main()