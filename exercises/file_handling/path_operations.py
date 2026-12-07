from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory(prefix="qa_artifacts_") as temp_directory:
    workspace = Path(temp_directory)

    reports_dir = workspace / "reports" / "execution"
    report_file = reports_dir / "results.txt"

    print("--- Before creation ---")

    print(f"Workspace exists: {workspace.exists()}")
    print(f"Reports exist: {reports_dir.exists()}")
    print(f"Report file exists: {report_file.exists()}")

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_file.touch()

    print("\n--- After creation ---")

    print(f"Reports exist: {reports_dir.exists()}")
    print(f"Reports is directory: {reports_dir.is_dir()}")
    print(f"Reports is file: {reports_dir.is_file()}")
    print(f"Report exists: {report_file.exists()}")
    print(f"Report is file: {report_file.is_file()}")
    print(f"Report is directory: {report_file.is_dir()}")
    print(f"File size: {report_file.stat().st_size} bytes")

    report_file.write_text(
        "TC-001: PASSED\nTC-002: FAILED\n",
        encoding="utf-8"
    )

    print("\n--- After writing ---")

    print(f"File size: {report_file.stat().st_size} bytes")
    print(f"Content:\n{report_file.read_text(encoding='utf-8')}")

    report_file.unlink()

    print("\n--- After deletion ---")

    print(f"Report exists: {report_file.exists()}")
    print(f"Reports directory exists: {reports_dir.exists()}")

print("\n--- After context manager exit ---")

print(f"Workspace exists: {workspace.exists()}")