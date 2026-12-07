from pathlib import Path


def find_repository_root(
    start_path: Path,
    marker: str = ".git",
    stop_at: Path | None = None,
    verbose: bool = False
) -> Path:

    current_path = start_path.resolve(strict=True)

    if current_path.is_file():
        current_path = current_path.parent

    boundary = (
        stop_at.resolve(strict=True)
        if stop_at is not None
        else None
    )

    if boundary is not None:
        if not boundary.is_dir():
            raise NotADirectoryError(
                f"Invalid search boundary: {boundary}"
            )

        if not current_path.is_relative_to(boundary):
            raise ValueError(
                "Starting path is outside the search boundary"
            )

    for candidate in (current_path, *current_path.parents):

        if verbose:
            print(f"Checking: {candidate}")

        if (candidate / marker).exists():
            return candidate

        if candidate == boundary:
            break

    raise FileNotFoundError(
        f"Project marker '{marker}' not found from {start_path}"
    )


def main() -> None:
    script_path = Path(__file__)

    repository_root = find_repository_root(script_path)

    print(f"\nRepository root: {repository_root}")

    print("\n--- Project paths ---")

    print(f"Tests: {repository_root / 'tests'}")
    print(f"Exercises: {repository_root / 'exercises'}")
    print(f"Requirements: {repository_root / 'requirements.txt'}")


if __name__ == "__main__":
    main()