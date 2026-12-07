import sys

from pathlib import Path
from tempfile import TemporaryDirectory

from artifact_manager import ArtifactManager


def create_manager(
    workspace: Path,
    run_id: str = "RUN-001"
) -> ArtifactManager:

    manager = ArtifactManager(workspace, run_id)
    manager.initialize()

    return manager


def expect_exception(
    action,
    expected_exception: type[Exception],
    expected_message: str | None = None
) -> None:

    try:
        action()

    except expected_exception as error:

        if expected_message is not None:
            assert expected_message in str(error), (
                f"Unexpected exception message: {error}"
            )

    else:
        raise AssertionError(
            f"Expected {expected_exception.__name__}"
        )

def test_initialization(workspace: Path) -> None:

    manager = create_manager(workspace)

    actual_categories = {
        path.name
        for path in manager.run_path.iterdir()
        if path.is_dir()
    }

    assert actual_categories == set(
        ArtifactManager.CATEGORIES
    )


def test_valid_path(workspace: Path) -> None:

    manager = create_manager(workspace)

    artifact = manager.get_artifact_path(
        "reports", "results.txt"
    )

    assert artifact == (
        manager.run_path / "reports" / "results.txt"
    )

    assert not artifact.exists()


def test_discovery(workspace: Path) -> None:

    manager = create_manager(workspace)

    report = manager.get_artifact_path(
        "reports", "results.txt"
    )

    log = manager.get_artifact_path(
        "logs", "execution.log"
    )

    report.touch()
    log.touch()

    assert manager.list_artifacts() == sorted(
        [report, log]
    )


def test_duplicate_run(workspace: Path) -> None:

    create_manager(workspace)

    duplicate = ArtifactManager(
        workspace, "RUN-001"
    )

    expect_exception(
        duplicate.initialize,
        FileExistsError
    )


def test_repeated_initialization(
    workspace: Path
) -> None:

    manager = create_manager(workspace)

    expect_exception(
        manager.initialize,
        RuntimeError,
        "already initialized"
    )


def test_before_initialization(
    workspace: Path
) -> None:

    manager = ArtifactManager(
        workspace, "RUN-001"
    )

    expect_exception(
        manager.list_artifacts,
        RuntimeError,
        "not initialized"
    )

    expect_exception(
        lambda: manager.get_category_path("reports"),
        RuntimeError,
        "not initialized"
    )

    expect_exception(
        lambda: manager.get_artifact_path(
            "reports", "results.txt"
        ),
        RuntimeError,
        "not initialized"
    )

def test_invalid_run_id(
    workspace: Path,
    run_id: str
) -> None:

    expect_exception(
        lambda: ArtifactManager(workspace, run_id),
        ValueError,
        "Invalid Run ID"
    )


def test_invalid_filename(
    workspace: Path,
    filename: str
) -> None:

    manager = create_manager(workspace)

    expect_exception(
        lambda: manager.get_artifact_path(
            "reports", filename
        ),
        ValueError,
        "Invalid Filename"
    )


def test_invalid_category(workspace: Path) -> None:

    manager = create_manager(workspace)

    expect_exception(
        lambda: manager.get_category_path("unknown"),
        ValueError,
        "Unsupported artifact category"
    )


def test_reserved_names(workspace: Path) -> None:

    manager = create_manager(workspace)

    reserved_names = [
        "CON",
        "NUL.txt",
        "AUX.log",
        "COM1.txt",
        "LPT1.txt"
    ]

    for name in reserved_names:

        expect_exception(
            lambda: manager.get_artifact_path(
                "reports", name
            ),
            ValueError,
            "Reserved filesystem name"
        )


def test_invalid_components(workspace: Path) -> None:

    manager = create_manager(workspace)

    invalid_names = [
        "",
        ".",
        "..",
        "nested/file.txt",
        "nested\\file.txt",
        "file:name.txt",
        "file name.txt",
        ".hidden",
        "file."
    ]

    for name in invalid_names:

        expect_exception(
            lambda: manager.get_artifact_path(
                "reports", name
            ),
            ValueError
        )

def test_run_isolation(workspace: Path) -> None:

    first = create_manager(workspace, "RUN-001")
    second = create_manager(workspace, "RUN-002")

    first_report = first.get_artifact_path(
        "reports", "results.txt"
    )

    second_report = second.get_artifact_path(
        "reports", "results.txt"
    )

    first_report.write_text(
        "First execution",
        encoding="utf-8"
    )

    second_report.write_text(
        "Second execution",
        encoding="utf-8"
    )

    assert first.run_path != second.run_path

    assert first_report.read_text(
        encoding="utf-8"
    ) == "First execution"

    assert second_report.read_text(
        encoding="utf-8"
    ) == "Second execution"

    assert first.list_artifacts() == [first_report]
    assert second.list_artifacts() == [second_report]


def test_nested_discovery(workspace: Path) -> None:

    manager = create_manager(workspace)

    reports = manager.get_category_path("reports")

    nested = reports / "archive"
    nested.mkdir()

    (nested / "old_report.txt").touch()

    report = manager.get_artifact_path(
        "reports", "results.txt"
    )

    report.touch()

    assert manager.list_artifacts() == [report]


def test_directory_as_artifact(
    workspace: Path
) -> None:

    manager = create_manager(workspace)

    reports = manager.get_category_path("reports")

    (reports / "results.txt").mkdir()

    expect_exception(
        lambda: manager.get_artifact_path(
            "reports", "results.txt"
        ),
        IsADirectoryError
    )


def test_existing_artifact(workspace: Path) -> None:

    manager = create_manager(workspace)

    artifact = manager.get_artifact_path(
        "reports", "results.txt"
    )

    artifact.write_text(
        "Original content",
        encoding="utf-8"
    )

    returned_path = manager.get_artifact_path(
        "reports", "results.txt"
    )

    assert returned_path == artifact

    assert returned_path.read_text(
        encoding="utf-8"
    ) == "Original content"

def main() -> int:

    if not __debug__:
        print(
            "ERROR: Regression execution requires "
            "assertions to be enabled.",
            file=sys.stderr
        )
        return 3

    scenarios = [
        ("TC-001", test_initialization),
        ("TC-002", test_valid_path),
        ("TC-003", test_discovery),
        ("TC-004", lambda w:
            test_invalid_run_id(w, "")),

        ("TC-005", lambda w:
            test_invalid_run_id(w, "../outside")),

        ("TC-006", lambda w:
            test_invalid_run_id(w, str(w / "outside"))),

        ("TC-007", lambda w:
            test_invalid_filename(w, "../unexpected.txt")),

        ("TC-008", lambda w:
            test_invalid_filename(w, str(w / "outside.txt"))),

        ("TC-009", test_invalid_category),
        ("TC-010", test_duplicate_run),
        ("TC-011", test_repeated_initialization),
        ("TC-012", test_before_initialization),
        ("TC-013", test_reserved_names),
        ("TC-014", test_invalid_components),
        ("TC-015", test_run_isolation),
        ("TC-016", test_nested_discovery),
        ("TC-017", test_directory_as_artifact),
        ("TC-018", test_existing_artifact)
    ]

    passed = 0
    failed = 0
    errors = 0

    for test_id, action in scenarios:

        try:
            with TemporaryDirectory(
                prefix=f"qa_{test_id}_"
            ) as temp_directory:

                action(Path(temp_directory))

        except AssertionError as error:

            failed += 1
            print(f"{test_id}: FAILED — {error}")

        except Exception as error:

            errors += 1

            print(
                f"{test_id}: ERROR — "
                f"{type(error).__name__}: {error}"
            )

        else:

            passed += 1
            print(f"{test_id}: PASSED")

    total = len(scenarios)

    print("\n--- Regression summary ---")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Errors: {errors}")
    print(f"Pass rate: {passed / total:.2%}")

    if errors:
        return 2

    if failed:
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
