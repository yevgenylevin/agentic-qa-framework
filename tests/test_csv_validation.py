import pytest

from exercises.file_handling.csv_validator import (
    CSVValidationError,
    EXPECTED_FIELDS,
    parse_status,
    parse_response_time,
    validate_record,
    load_dataset
)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("100", 100),
        ("200", 200),
        ("599", 599)
    ]
)
def test_valid_status(value, expected):
    result = parse_status(value, "expected_status")

    assert result == expected
    assert type(result) is int


@pytest.mark.parametrize(
    "value",
    ["99", "600", "abc", "", None, "200.5"]
)
def test_invalid_status(value):
    with pytest.raises(CSVValidationError):
        parse_status(value, "expected_status")


@pytest.mark.parametrize(
    "value, allow_zero, expected",
    [
        ("0.8", False, 0.8),
        ("1.0", False, 1.0),
        ("0", True, 0.0)
    ]
)
def test_valid_response_time(value, allow_zero, expected):
    result = parse_response_time(
        value,
        "response_time",
        allow_zero=allow_zero
    )

    assert result == expected
    assert type(result) is float


@pytest.mark.parametrize(
    "value",
    [
        "0",
        "-0.5",
        "nan",
        "inf",
        "-inf",
        "1e999",
        "abc",
        "",
        None
    ]
)
def test_invalid_response_time(value):
    with pytest.raises(CSVValidationError):
        parse_response_time(value, "response_time")

@pytest.fixture
def valid_record():
    return {
        "id": "TC-001",
        "description": "Successful login",
        "expected_status": "200",
        "actual_status": "200",
        "max_response_time": "1.0",
        "actual_response_time": "0.8"
    }

def test_valid_record(valid_record):
    result = validate_record(valid_record)

    assert result == {
        "id": "TC-001",
        "description": "Successful login",
        "expected_status": 200,
        "actual_status": 200,
        "max_response_time": 1.0,
        "actual_response_time": 0.8
    }

    assert type(result["expected_status"]) is int
    assert type(result["actual_status"]) is int
    assert type(result["max_response_time"]) is float
    assert type(result["actual_response_time"]) is float

@pytest.mark.parametrize(
    "changes, expected_error",
    [
        (
            {"actual_response_time": None},
            "missing column value"
        ),
        (
            {None: ["unexpected"]},
            "Unexpected extra columns"
        ),
        (
            {"actual_status": ""},
            "empty value"
        ),
        (
            {"id": "INVALID-001"},
            "Invalid test ID"
        ),
        (
            {"browser": "Chromium"},
            "Unexpected fields"
        ),
        (
            {"expected_status": 200},
            "expected a string"
        ),
        (
            {"expected_status": "abc"},
            "invalid integer"
        )
    ]
)
def test_invalid_record(
    valid_record,
    changes,
    expected_error
):
    valid_record.update(changes)

    with pytest.raises(
        CSVValidationError,
        match=expected_error
    ):
        validate_record(valid_record)


def test_missing_record_field(valid_record):
    del valid_record["description"]

    with pytest.raises(
        CSVValidationError,
        match="Missing fields"
    ):
        validate_record(valid_record)

@pytest.fixture
def valid_dataset():
    header = ",".join(EXPECTED_FIELDS)
    row = "TC-001,Successful login,200,200,1.0,0.8"

    return f"{header}\n{row}\n"


@pytest.mark.parametrize(
    "encoding",
    ["utf-8", "utf-8-sig"]
)
def test_load_valid_dataset(
    tmp_path,
    valid_dataset,
    encoding
):
    dataset_path = tmp_path / "dataset.csv"

    dataset_path.write_text(
        valid_dataset,
        encoding=encoding,
        newline=""
    )

    records = load_dataset(dataset_path)

    assert len(records) == 1
    assert records[0]["id"] == "TC-001"
    assert records[0]["expected_status"] == 200
    assert records[0]["actual_response_time"] == 0.8

@pytest.mark.parametrize(
    "content, expected_error",
    [
        (
            "",
            "CSV header is missing"
        ),
        (
            ",".join(EXPECTED_FIELDS) + "\n",
            "CSV dataset contains no test records"
        ),
        (
            ",".join(EXPECTED_FIELDS) + ",id\n",
            "Duplicate headers"
        ),
        (
            ",".join(EXPECTED_FIELDS[:-1]) + "\n",
            "Missing headers"
        ),
        (
            ",".join(EXPECTED_FIELDS) + ",browser\n",
            "Unexpected headers"
        ),
        (
            ",".join(EXPECTED_FIELDS)
            + '\nTC-001,"Unterminated description\n',
            "Malformed CSV"
        )
    ],
    ids=[
        "empty-file",
        "header-only",
        "duplicate-header",
        "missing-header",
        "unexpected-header",
        "malformed-syntax"
    ]
)
def test_invalid_dataset(
    tmp_path,
    content,
    expected_error
):
    dataset_path = tmp_path / "invalid.csv"

    dataset_path.write_text(
        content,
        encoding="utf-8",
        newline=""
    )

    with pytest.raises(
        CSVValidationError,
        match=expected_error
    ):
        load_dataset(dataset_path)

def test_duplicate_ids(tmp_path, valid_dataset):
    dataset_path = tmp_path / "duplicates.csv"

    content = (
        valid_dataset
        + "TC-001,Duplicate test,200,200,1.0,0.7\n"
    )

    dataset_path.write_text(
        content,
        encoding="utf-8",
        newline=""
    )

    with pytest.raises(
        CSVValidationError,
        match="Duplicate test ID: TC-001"
    ):
        load_dataset(dataset_path)


def test_reordered_columns(tmp_path):
    dataset_path = tmp_path / "reordered.csv"

    content = (
        "description,id,actual_status,expected_status,"
        "actual_response_time,max_response_time\n"
        "Successful login,TC-001,200,200,0.8,1.0\n"
    )

    dataset_path.write_text(
        content,
        encoding="utf-8",
        newline=""
    )

    records = load_dataset(dataset_path)

    assert len(records) == 1
    assert records[0]["id"] == "TC-001"
    assert records[0]["max_response_time"] == 1.0


@pytest.mark.parametrize(
    "line_ending",
    ["\n", "\r\n"],
    ids=["LF", "CRLF"]
)
def test_multiline_description(tmp_path, line_ending):
    dataset_path = tmp_path / "multiline.csv"

    description = f"First line{line_ending}Second line"

    content = (
        ",".join(EXPECTED_FIELDS)
        + f'\nTC-001,"{description}",200,200,1.0,0.8\n'
    )

    dataset_path.write_text(
        content,
        encoding="utf-8",
        newline=""
    )

    records = load_dataset(dataset_path)

    assert len(records) == 1
    assert records[0]["description"] == description


def test_invalid_encoding(tmp_path):
    dataset_path = tmp_path / "invalid_encoding.csv"

    dataset_path.write_bytes(b"\xff\xfe\xff")

    with pytest.raises(
        CSVValidationError,
        match="Cannot read CSV"
    ):
        load_dataset(dataset_path)


def test_nonexistent_dataset(tmp_path):
    dataset_path = tmp_path / "nonexistent.csv"

    with pytest.raises(
        CSVValidationError,
        match="Cannot read CSV"
    ):
        load_dataset(dataset_path)
