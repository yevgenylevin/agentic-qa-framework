from pathlib import Path
from tempfile import TemporaryDirectory

from artifact_manager import ArtifactManager


def inspect_containment(
    scenario: str,
    path: Path,
    boundary: Path
) -> None:

    resolved_path = path.resolve()
    resolved_boundary = boundary.resolve()

    contained = resolved_path.is_relative_to(
        resolved_boundary
    )

    print(f"\n--- {scenario} ---")
    print(f"Target: {resolved_path}")
    print(f"Boundary: {resolved_boundary}")
    print(f"Contained: {contained}")

    if not contained:
        print("DEFECT REPRODUCED")


def main() -> None:
    with TemporaryDirectory(
        prefix="qa_artifact_defects_"
    ) as temp_directory:

        workspace = Path(temp_directory)
        base_path = workspace / "artifacts"

        manager = ArtifactManager(base_path, "RUN-001")
        manager.initialize()

        reports = manager.get_category_path("reports")

        inspect_containment(
            "DEF-001: Category escape",
            manager.get_artifact_path(
                "reports", "../unexpected.txt"
            ),
            reports
        )

        inspect_containment(
            "DEF-002: Absolute filename",
            manager.get_artifact_path(
                "reports",
                str(workspace / "outside.txt")
            ),
            manager.run_path
        )

        traversal_manager = ArtifactManager(
            base_path,
            "../another_directory"
        )

        inspect_containment(
            "DEF-003: Run ID traversal",
            traversal_manager.run_path,
            base_path
        )

        absolute_manager = ArtifactManager(
            base_path,
            str(workspace / "outside_run")
        )

        inspect_containment(
            "DEF-004: Absolute run ID",
            absolute_manager.run_path,
            base_path
        )

        duplicate_manager = ArtifactManager(
            base_path,
            "RUN-001"
        )

        print("\n--- DEF-005: Duplicate run ID ---")

        print(
            f"Same run directory: "
            f"{manager.run_path == duplicate_manager.run_path}"
        )

        empty_manager = ArtifactManager(
            base_path,
            ""
        )

        print("\n--- DEF-006: Empty run ID ---")

        print(
            f"Run equals base directory: "
            f"{empty_manager.run_path == base_path.resolve()}"
        )


if __name__ == "__main__":
    main()