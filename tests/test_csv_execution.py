import csv

import pytest

from exercises.file_handling.csv_validator import (
    EXPECTED_FIELDS,
    load_dataset
)

from exercises.file_handling.csv_test_runner import (
    REPORT_FIELDS,
    execute_test,
    execute_dataset,
    write_report
)


@pytest.fixture
def valid_test_record():
    return {
        "id": "TC-001",
        "description": "Successful login",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.8
    }


@pytest.mark.parametrize(
    "actual_status, actual_time, expected_verdict",
    [
        (200, 0.8, "PASSED"),
        (404, 0.8, "FAILED"),
        (200, 1.5, "FAILED"),
        (404, 1.5, "FAILED"),
        (200, 1.0, "PASSED"),
        (200, 0.0, "PASSED")
    ],
    ids=[
        "all-checks-pass",
        "status-failure",
        "performance-failure",
        "multiple-failures",
        "exact-time-boundary",
        "zero-response-time"
    ]
)
def test_execute_test(
    valid_test_record,
    actual_status,
    actual_time,
    expected_verdict
):
    valid_test_record["actual_status"] = actual_status
    valid_test_record["actual_response_time"] = actual_time

    result = execute_test(valid_test_record)

    assert result["status"] == expected_verdict
    assert result["id"] == "TC-001"
    assert result["duration"] == actual_time
    assert set(result) == set(REPORT_FIELDS)

    if actual_status != 200:
        assert "Expected status" in result["message"]

    if actual_time > 1.0:
        assert "exceeds limit" in result["message"]

    if expected_verdict == "PASSED":
        assert result["message"] == "All checks passed"


def test_execute_dataset(valid_test_record):
    second_record = {
        **valid_test_record,
        "id": "TC-002",
        "actual_status": 404
    }

    results = execute_dataset([
        valid_test_record,
        second_record
    ])

    assert len(results) == 2
    assert [result["status"] for result in results] == [
        "PASSED",
        "FAILED"
    ]
    assert [result["id"] for result in results] == [
        "TC-001",
        "TC-002"
    ]

def test_report_roundtrip(tmp_path, valid_test_record):
    valid_test_record["description"] = "Search by name, email"

    result = execute_test(valid_test_record)

    report_path = tmp_path / "reports" / "results.csv"

    write_report([result], report_path)

    assert report_path.is_file()

    with report_path.open(
        encoding="utf-8",
        newline=""
    ) as file:
        reader = csv.DictReader(file)

        assert reader.fieldnames == list(REPORT_FIELDS)

        rows = list(reader)

    assert len(rows) == 1

    assert rows[0] == {
        **result,
        "duration": str(result["duration"])
    }


@pytest.mark.parametrize(
    "defect",
    ["missing-field", "extra-field"]
)
def test_invalid_report_schema(
    tmp_path,
    valid_test_record,
    defect
):
    result = execute_test(valid_test_record)

    if defect == "missing-field":
        del result["message"]
    else:
        result["browser"] = "Chromium"

    report_path = tmp_path / "invalid_report.csv"

    with pytest.raises(
        ValueError,
        match="Invalid report schema"
    ):
        write_report([result], report_path)

    assert not report_path.exists()


def test_existing_report_preserved(
    tmp_path,
    valid_test_record
):
    report_path = tmp_path / "existing_report.csv"

    original_content = "Existing report content"

    report_path.write_text(
        original_content,
        encoding="utf-8"
    )

    valid_result = execute_test(valid_test_record)

    invalid_result = valid_result.copy()
    del invalid_result["message"]

    with pytest.raises(
        ValueError,
        match="Invalid report schema"
    ):
        write_report(
            [valid_result, invalid_result],
            report_path
        )

    assert report_path.read_text(
        encoding="utf-8"
    ) == original_content

def test_csv_execution_integration(tmp_path):
    dataset_path = tmp_path / "dataset.csv"
    report_path = tmp_path / "report.csv"

    content = (
        ",".join(EXPECTED_FIELDS)
        + "\n"
        + "TC-001,Successful login,200,200,1.0,0.8\n"
        + "TC-002,Missing resource,200,404,1.0,0.7\n"
        + "TC-003,Slow response,200,200,1.0,1.5\n"
    )

    dataset_path.write_text(
        content,
        encoding="utf-8",
        newline=""
    )

    records = load_dataset(dataset_path)
    results = execute_dataset(records)

    write_report(results, report_path)

    with report_path.open(
        encoding="utf-8",
        newline=""
    ) as file:
        report_rows = list(csv.DictReader(file))

    assert len(records) == 3
    assert len(results) == 3
    assert len(report_rows) == 3

    assert [row["status"] for row in report_rows] == [
        "PASSED",
        "FAILED",
        "FAILED"
    ]

    assert "Expected status" in report_rows[1]["message"]
    assert "exceeds limit" in report_rows[2]["message"]
