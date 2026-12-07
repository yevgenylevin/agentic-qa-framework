from pathlib import Path
from tempfile import TemporaryDirectory

from repository_discovery import find_repository_root


def validate_root(
    test_id: str,
    start_path: Path,
    expected_root: Path,
    **kwargs
) -> None:

    actual_root = find_repository_root(start_path, **kwargs)

    assert actual_root == expected_root.resolve(), (
        f"{test_id}: Expected {expected_root}, "
        f"got {actual_root}"
    )

    print(f"{test_id}: PASSED")


def validate_exception(
    test_id: str,
    start_path: Path,
    expected_exception: type[Exception],
    **kwargs
) -> None:

    try:
        find_repository_root(start_path, **kwargs)

    except expected_exception:
        print(f"{test_id}: PASSED")

    else:
        raise AssertionError(
            f"{test_id}: Expected "
            f"{expected_exception.__name__}"
        )


def main() -> None:
    with TemporaryDirectory(
        prefix="qa_repository_"
    ) as temp_directory:

        workspace = Path(temp_directory)

        repository = workspace / "repository"
        nested_directory = repository / "src" / "tests"

        nested_directory.mkdir(parents=True)
        (repository / ".git").mkdir()

        script = nested_directory / "example.py"
        script.touch()

        nested_repository = repository / "subproject"
        nested_repository.mkdir()
        (nested_repository / ".git").mkdir()

        worktree = workspace / "worktree"
        worktree.mkdir()
        (worktree / ".git").touch()

        standalone = workspace / "standalone"
        standalone.mkdir()
        (standalone / "COURSE_STATE.md").touch()

        isolated = repository / "isolated"
        isolated.mkdir()

        validate_root(
            "TC-001", repository, repository
        )

        validate_root(
            "TC-002", nested_directory, repository
        )

        validate_root(
            "TC-003", script, repository
        )

        validate_root(
            "TC-004",
            nested_repository,
            nested_repository
        )

        validate_root(
            "TC-005", worktree, worktree
        )

        validate_exception(
            "TC-006",
            standalone,
            FileNotFoundError,
            stop_at=workspace
        )

        validate_exception(
            "TC-007",
            repository / "nonexistent",
            FileNotFoundError
        )

        validate_root(
            "TC-008",
            standalone,
            standalone,
            marker="COURSE_STATE.md"
        )

        validate_root(
            "TC-009",
            nested_directory,
            repository,
            stop_at=repository
        )

        validate_exception(
            "TC-010",
            isolated,
            FileNotFoundError,
            stop_at=isolated
        )

        validate_exception(
            "TC-011",
            standalone,
            ValueError,
            stop_at=repository
        )

        validate_exception(
            "TC-012",
            nested_directory,
            NotADirectoryError,
            stop_at=script
        )

        validate_exception(
            "TC-013",
            nested_directory,
            FileNotFoundError,
            stop_at=workspace / "nonexistent"
        )

        validate_root(
            "TC-014",
            isolated,
            repository
        )

        print("\nAll 14 regression scenarios passed.")


if __name__ == "__main__":
    main()