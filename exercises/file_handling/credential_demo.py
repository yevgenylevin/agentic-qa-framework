from pathlib import Path
from tempfile import TemporaryDirectory

from exercises.file_handling.credential_loader import (
    load_required_secret,
)

from exercises.file_handling.environment_validator import (
    EnvironmentVariableError,
)


def main() -> None:

    with TemporaryDirectory() as directory:

        env_path = Path(directory) / ".env"

        env_path.write_text(
            "QA_API_TOKEN=dummy-file-token\n",
            encoding="utf-8",
        )

        print("--- File Credential ---")

        secret = load_required_secret(
            "QA_API_TOKEN",
            env_path=env_path,
            process_environment={},
        )

        print(f"String: {secret}")
        print(f"Representation: {secret!r}")
        print(f"Dictionary: {{'token': {secret!r}}}")

        print(
            f"Correct credential retrieved: "
            f"{secret.reveal() == 'dummy-file-token'}"
        )

        print("\n--- Process Credential ---")

        secret = load_required_secret(
            "QA_API_TOKEN",
            env_path=env_path,
            process_environment={
                "QA_API_TOKEN": "dummy-process-token",
            },
        )

        print(f"Credential: {secret}")

        print(
            f"Process precedence correct: "
            f"{secret.reveal() == 'dummy-process-token'}"
        )

        print("\n--- Whitespace Preservation ---")

        secret = load_required_secret(
            "QA_API_TOKEN",
            env_path=env_path,
            process_environment={
                "QA_API_TOKEN": "  dummy-token  ",
            },
        )

        print(
            f"Original value preserved: "
            f"{secret.reveal() == '  dummy-token  '}"
        )

        print("\n--- Negative Scenarios ---")

        scenarios = [
            (
                "Empty process credential",
                {"QA_API_TOKEN": ""},
                env_path,
            ),
            (
                "Whitespace process credential",
                {"QA_API_TOKEN": "   "},
                env_path,
            ),
            (
                "Missing credential",
                {},
                Path(directory) / "missing.env",
            ),
        ]

        for description, environment, path in scenarios:

            try:

                load_required_secret(
                    "QA_API_TOKEN",
                    env_path=path,
                    process_environment=environment,
                )

                print(f"{description}: UNEXPECTED SUCCESS")

            except EnvironmentVariableError as error:

                print(f"{description}: {error}")

        print("\n--- Redaction Verification ---")

        secret = load_required_secret(
            "QA_API_TOKEN",
            env_path=env_path,
            process_environment={},
        )

        actual_value = secret.reveal()

        representations = [
            str(secret),
            repr(secret),
            f"{secret}",
            f"{secret!r}",
            repr({"token": secret}),
            repr([secret]),
        ]

        for index, representation in enumerate(
            representations,
            start=1,
        ):

            print(
                f"Representation {index} protected: "
                f"{actual_value not in representation}"
            )


if __name__ == "__main__":
    main()