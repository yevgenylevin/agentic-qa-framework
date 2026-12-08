from exercises.file_handling import (
    yaml_file_operations as operations
)


def test_yaml_round_trip(tmp_path):

    original = {
        "project": {
            "name": "QA Framework",
            "version": "1.0"
        },
        "browser": {
            "headless": True,
            "timeout": 30000
        },
        "reporting": {
            "formats": ["json", "csv"]
        },
        "proxy": None
    }

    output_path = (
        tmp_path
        / "generated"
        / "configuration.yaml"
    )

    operations.save_configuration(
        original,
        output_path
    )

    assert output_path.is_file()

    restored = operations.load_configuration(
        output_path
    )

    assert restored == original
    assert restored is not original

    assert type(restored["project"]["version"]) is str
    assert type(restored["browser"]["headless"]) is bool
    assert type(restored["browser"]["timeout"]) is int

def test_configuration_console_output(
    tmp_path,
    monkeypatch,
    capsys
):

    source_path = tmp_path / "qa_config.yaml"
    output_path = tmp_path / "export.yaml"

    original_content = operations.CONFIG_PATH.read_bytes()

    source_path.write_bytes(original_content)

    monkeypatch.setattr(
        operations,
        "CONFIG_PATH",
        source_path
    )

    monkeypatch.setattr(
        operations,
        "OUTPUT_PATH",
        output_path
    )

    operations.main()

    captured = capsys.readouterr()

    lines = captured.out.splitlines()

    assert lines.count(
        "--- Reporting Configuration ---"
    ) == 1

    assert lines.count(
        "--- YAML Serialization ---"
    ) == 1

    assert lines.count(
        "--- Round-Trip Verification ---"
    ) == 1

    report_lines = [
        line
        for line in lines
        if line.startswith("Report format:")
    ]

    assert report_lines == [
        "Report format: json",
        "Report format: csv"
    ]

    assert "Round-trip verification: PASSED" in lines

    assert captured.err == ""

    assert output_path.is_file()

    assert source_path.read_bytes() == original_content

    assert (
        operations.load_configuration(output_path)
        == operations.load_configuration(source_path)
    )