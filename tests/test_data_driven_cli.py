import csv
import json
import os
import subprocess
import sys

from pathlib import Path

import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

CLI_MODULE = "exercises.data_driven_framework.cli"

DEFAULT_DATASET = (
    REPOSITORY_ROOT
    / "exercises"
    / "file_handling"
    / "csv_test_data.csv"
)


@pytest.fixture
def isolated_environment():

    return {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith("QA_")
    }


@pytest.fixture
def invoke_cli(tmp_path, isolated_environment):

    def invoke(*arguments):

        return subprocess.run(
            [
                sys.executable,
                "-m",
                CLI_MODULE,
                *arguments,
            ],
            cwd=REPOSITORY_ROOT,
            env=isolated_environment,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )

    return invoke


@pytest.fixture
def cli_arguments(tmp_path):

    return [
        "--environment", "staging",
        "--run-id", "RUN-001",
        "--env-file", str(tmp_path / ".env"),
        "--output-dir", str(tmp_path / "artifacts"),
    ]


@pytest.fixture
def passing_dataset(tmp_path):

    dataset_path = tmp_path / "passing.csv"

    with DEFAULT_DATASET.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:

        reader = csv.DictReader(file)

        fields = reader.fieldnames
        records = list(reader)

    for record in records:

        record["actual_status"] = record["expected_status"]
        record["actual_response_time"] = "0.0"

    with dataset_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(records)

    return dataset_path


def test_successful_execution(
    tmp_path,
    invoke_cli,
    cli_arguments,
    passing_dataset,
):

    result = invoke_cli(
        *cli_arguments,
        "--dataset", str(passing_dataset),
    )

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""

    assert "Passed: 5" in result.stdout
    assert "Failed: 0" in result.stdout
    assert "Exit code: 0" in result.stdout

    report_directory = (
        tmp_path / "artifacts" / "RUN-001" / "reports"
    )

    assert (report_directory / "execution_report.csv").is_file()

    report = json.loads(
        (report_directory / "execution_report.json")
        .read_text(encoding="utf-8")
    )

    assert report["exit_code"] == 0

    assert report["summary"] == {
        "total": 5,
        "passed": 5,
        "failed": 0,
        "errors": 0,
        "pass_rate": 100.0,
    }


def test_mixed_execution(
    tmp_path,
    invoke_cli,
    cli_arguments,
):

    result = invoke_cli(*cli_arguments)

    assert result.returncode == 1, result.stderr
    assert result.stderr == ""

    assert "Passed: 3" in result.stdout
    assert "Failed: 2" in result.stdout
    assert "Exit code: 1" in result.stdout

    report_directory = (
        tmp_path / "artifacts" / "RUN-001" / "reports"
    )

    assert (report_directory / "execution_report.json").is_file()
    assert (report_directory / "execution_report.csv").is_file()


@pytest.mark.parametrize(
    "scenario",
    ["invalid", "missing"],
)
def test_dataset_errors(
    tmp_path,
    invoke_cli,
    cli_arguments,
    scenario,
):

    dataset_path = tmp_path / "invalid.csv"

    if scenario == "invalid":

        dataset_path.write_text(
            "invalid_header\ninvalid_value\n",
            encoding="utf-8",
        )

    result = invoke_cli(
        *cli_arguments,
        "--dataset", str(dataset_path),
    )

    assert result.returncode == 2
    assert "CSVValidationError" in result.stderr
    assert "EXECUTION ERROR" in result.stderr

    assert not (tmp_path / "artifacts").exists()


def test_configuration_error(
    tmp_path,
    invoke_cli,
    cli_arguments,
):

    env_path = tmp_path / ".env"

    env_path.write_text(
        "QA_RETRIES=6\n",
        encoding="utf-8",
    )

    result = invoke_cli(*cli_arguments)

    assert result.returncode == 2
    assert "EnvironmentVariableError" in result.stderr
    assert "QA_RETRIES" in result.stderr

    assert not (tmp_path / "artifacts").exists()


def test_duplicate_run_id(
    tmp_path,
    invoke_cli,
    cli_arguments,
):

    first = invoke_cli(*cli_arguments)

    assert first.returncode == 1, first.stderr

    report_directory = (
        tmp_path / "artifacts" / "RUN-001" / "reports"
    )

    original_reports = {
        path: path.read_bytes()
        for path in report_directory.iterdir()
        if path.is_file()
    }

    assert len(original_reports) == 2

    second = invoke_cli(*cli_arguments)

    assert second.returncode == 2
    assert "FileExistsError" in second.stderr

    for path, content in original_reports.items():

        assert path.read_bytes() == content


@pytest.mark.parametrize(
    "arguments,expected_message",
    [
        pytest.param(
            ["--environment", "staging"],
            "--run-id",
            id="missing-run-id",
        ),
        pytest.param(
            [
                "--environment", "unknown",
                "--run-id", "RUN-001",
            ],
            "invalid choice",
            id="unsupported-environment",
        ),
    ],
)
def test_invalid_cli_arguments(
    invoke_cli,
    arguments,
    expected_message,
):

    result = invoke_cli(*arguments)

    assert result.returncode == 2
    assert expected_message in result.stderr


def test_help_command(invoke_cli):

    result = invoke_cli("--help")

    assert result.returncode == 0
    assert result.stderr == ""

    assert "--environment" in result.stdout
    assert "--dataset" in result.stdout
    assert "--run-id" in result.stdout
    assert "--env-file" in result.stdout
    assert "--output-dir" in result.stdout