from pathlib import Path
from tempfile import TemporaryDirectory

artifact_paths = [
    "reports/smoke.txt",
    "reports/regression.txt",
    "reports/summary.json",
    "reports/archive/previous.txt",
    "logs/execution.log",
    "logs/errors.log",
    "screenshots/failure.png",
    "README.txt",
]

with TemporaryDirectory(prefix="qa_discovery_") as temp_directory:
    workspace = Path(temp_directory)

    for relative_path in artifact_paths:
        artifact = workspace / relative_path
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.touch()

    print("--- Immediate workspace contents ---")

    for path in sorted(workspace.iterdir()):
        print(path.relative_to(workspace))

    print("\n--- Root-level text files ---")

    for path in sorted(workspace.glob("*.txt")):
        print(path.relative_to(workspace))

    print("\n--- Report text files ---")

    for path in sorted((workspace / "reports").glob("*.txt")):
        print(path.relative_to(workspace))

    print("\n--- Recursive text file discovery ---")

    for path in sorted(workspace.rglob("*.txt")):
        print(path.relative_to(workspace))

    print("\n--- All files ---")

    files = [
        path
        for path in workspace.rglob("*")
        if path.is_file()
    ]

    for path in sorted(files):
        print(path.relative_to(workspace))

    print(f"\nTotal files: {len(files)}")