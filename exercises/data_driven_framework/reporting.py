from pathlib import Path

from exercises.file_handling.artifact_manager import (
    ArtifactManager,
)

from exercises.file_handling.csv_test_runner import (
    write_report,
)

from exercises.structured_data.json_atomic_write import (
    write_json_atomic,
)


def persist_reports(
    execution: dict,
    artifact_base: Path,
    run_id: str,
) -> list[Path]:

    reporting = execution["configuration"]["reporting"]

    if not reporting["enabled"]:
        return []

    manager = ArtifactManager(
        artifact_base,
        run_id,
    )

    manager.initialize()

    if "json" in reporting["formats"]:

        json_path = manager.get_artifact_path(
            "reports",
            "execution_report.json",
        )

        write_json_atomic(
            json_path,
            {
                "run_id": run_id,
                "environment": execution["environment"],
                "summary": execution["summary"],
                "results": execution["results"],
                "exit_code": execution["exit_code"],
            },
        )

    if "csv" in reporting["formats"]:

        csv_path = manager.get_artifact_path(
            "reports",
            "execution_report.csv",
        )

        csv_results = [
            {
                "id": result["test_id"],
                "description": result["description"],
                "status": result["status"],
                "duration": result["duration"],
                "message": result["message"],
            }
            for result in execution["results"]
        ]

        write_report(
            csv_results,
            csv_path,
        )

    return manager.list_artifacts()