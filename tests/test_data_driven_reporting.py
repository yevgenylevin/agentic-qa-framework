import csv
import json

from pathlib import Path

import pytest

from exercises.data_driven_framework.orchestrator import (
    execute_run,
)

from exercises.data_driven_framework.reporting import (
    persist_reports,
)


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "exercises"
    / "file_handling"
    / "csv_test_data.csv"
)


@pytest.fixture
def execution(tmp_path):

    return execute_run(
        "staging",
        DATASET_PATH,
        env_path=tmp_path / ".env",
        process_environment={},
    )


@pytest.mark.parametrize(
    "enabled,formats,expected_files",
    [
        pytest.param(
            True,
            ["json", "csv"],
            {
                "execution_report.json",
                "execution_report.csv",
            },
            id="both-formats",
        ),
        pytest.param(
            True,
            ["json"],
            {"execution_report.json"},
            id="json-only",
        ),
        pytest.param(
            True,
            ["csv"],
            {"execution_report.csv"},
            id="csv-only",
        ),
        pytest.param(
            False,
            ["json", "csv"],
            set(),
            id="reporting-disabled",
        ),
    ],
)
def test_reporting_configuration(
    tmp_path,
    enabled,
    formats,
    expected_files,
):

    execution = execute_run(
        "staging",
        DATASET_PATH,
        env_path=tmp_path / ".env",
        process_environment={},
        runtime_overrides={
            "reporting": {
                "enabled": enabled,
                "formats": formats,
            },
        },
    )

    artifact_base = tmp_path / "artifacts"

    artifacts = persist_reports(
        execution,
        artifact_base,
        "RUN-001",
    )

    assert {
        artifact.name
        for artifact in artifacts
    } == expected_files

    assert len(artifacts) == len(expected_files)

    if enabled:

        assert (
            artifact_base / "RUN-001" / "reports"
        ).is_dir()

    else:

        assert not artifact_base.exists()


def test_report_content_consistency(
    tmp_path,
    execution,
):

    artifacts = persist_reports(
        execution,
        tmp_path,
        "RUN-001",
    )

    paths = {
        artifact.suffix: artifact
        for artifact in artifacts
    }

    with paths[".json"].open(
        encoding="utf-8",
    ) as file:

        json_report = json.load(file)

    with paths[".csv"].open(
        encoding="utf-8",
        newline="",
    ) as file:

        csv_results = list(
            csv.DictReader(file)
        )

    assert json_report["run_id"] == "RUN-001"
    assert json_report["environment"] == "staging"
    assert json_report["exit_code"] == 1

    assert json_report["summary"] == {
        "total": 5,
        "passed": 3,
        "failed": 2,
        "errors": 0,
        "pass_rate": 60.0,
    }

    assert "configuration" not in json_report

    assert (
        json_report["results"]
        == execution["results"]
    )

    assert len(csv_results) == 5

    normalized_csv = [
        {
            "test_id": row["id"],
            "description": row["description"],
            "status": row["status"],
            "duration": float(row["duration"]),
            "message": row["message"],
        }
        for row in csv_results
    ]

    assert normalized_csv == json_report["results"]

    assert (
        normalized_csv[-1]["description"]
        == "Search by name, email"
    )


def test_execution_artifact_isolation(
    tmp_path,
    execution,
):

    first_artifacts = persist_reports(
        execution,
        tmp_path,
        "RUN-001",
    )

    original_content = {
        artifact: artifact.read_bytes()
        for artifact in first_artifacts
    }

    second_artifacts = persist_reports(
        execution,
        tmp_path,
        "RUN-002",
    )

    assert len(first_artifacts) == 2
    assert len(second_artifacts) == 2

    assert set(first_artifacts).isdisjoint(
        second_artifacts
    )

    for artifact, content in original_content.items():

        assert artifact.read_bytes() == content

    assert (tmp_path / "RUN-001").is_dir()
    assert (tmp_path / "RUN-002").is_dir()


def test_duplicate_execution_id(
    tmp_path,
    execution,
):

    artifacts = persist_reports(
        execution,
        tmp_path,
        "RUN-001",
    )

    original_content = {
        artifact: artifact.read_bytes()
        for artifact in artifacts
    }

    with pytest.raises(FileExistsError):

        persist_reports(
            execution,
            tmp_path,
            "RUN-001",
        )

    for artifact, content in original_content.items():

        assert artifact.read_bytes() == content