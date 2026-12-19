import argparse
import subprocess
import sys
import tarfile
from pathlib import PurePosixPath


SOURCE_DIRECTORIES = {
    "exercises", "tests", "integration_tests", "tools", "docs",
}

ROOT_FILES = {
    "conftest.py", "pytest.ini", "requirements.txt", "README.md",
    "AGENTS.md", "COURSE_NOTES.md", "COURSE_STATE.md", ".gitignore",
}

EXCLUDED_NAMES = {
    ".git", ".venv", "__pycache__", ".pytest_cache",
    ".env", ".gad-recovery", ".qa-reports", ".vscode",
    "test-results", "playwright-report", "node_modules",
    "test_report.txt",
}

EXCLUDED_TREES = (
    "exercises/oop/mini_framework/output",
    "exercises/file_handling/generated",
)


def approved_path(name):
    if name == ".env.example":
        return True

    parts = PurePosixPath(name).parts

    if any(
        part in EXCLUDED_NAMES
        or part.startswith(".env.")
        or part.endswith(".pyc")
        for part in parts
    ):
        return False

    if any(
        name == prefix or name.startswith(prefix + "/")
        for prefix in EXCLUDED_TREES
    ):
        return False

    return name in ROOT_FILES or parts[0] in SOURCE_DIRECTORIES


def committed_manifest(revision):
    output = subprocess.check_output([
        "git", "ls-tree", "-r", "-z", "--full-tree", revision,
    ])

    expected = {}

    for record in output.split(b"\0"):
        if not record:
            continue

        metadata, raw_name = record.split(b"\t", 1)
        mode, kind, object_id = metadata.decode("ascii").split()
        name = raw_name.decode("utf-8")

        if not approved_path(name):
            continue

        if kind != "blob" or mode not in ("100644", "100755"):
            raise ValueError("Unsupported committed source entry")

        expected[name] = object_id

    if not expected:
        raise ValueError("Empty committed source manifest")

    return expected


def verify_archive(expected, source):
    seen = set()

    with tarfile.open(fileobj=source, mode="r|*") as archive:
        for member in archive:
            path = PurePosixPath(member.name)

            if (
                path.is_absolute()
                or ".." in path.parts
                or not path.parts
                or path.parts[0] != "workspace"
            ):
                raise ValueError("Unexpected archive path")

            if member.isdir():
                continue

            if not member.isfile():
                raise ValueError("Unsupported image source entry")

            name = "/".join(path.parts[1:])

            if name in seen or name not in expected:
                raise ValueError("Unexpected or duplicate image file")

            committed = subprocess.check_output([
                "git", "cat-file", "blob", expected[name],
            ])

            if member.size != len(committed):
                raise ValueError("Committed source size mismatch")

            with archive.extractfile(member) as content:
                if content.read() != committed:
                    raise ValueError("Committed source content mismatch")

            seen.add(name)

    if seen != set(expected):
        raise ValueError("Incomplete committed source manifest")

    print(f"Verified committed source files: {len(seen)}")
    print("Unexpected source files: 0")
    print("Committed source verification: PASS")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("revision")
    parser.add_argument("--manifest-only", action="store_true")
    args = parser.parse_args()

    try:
        expected = committed_manifest(args.revision)

        if args.manifest_only:
            print(f"Expected committed source files: {len(expected)}")
        else:
            verify_archive(expected, sys.stdin.buffer)

            while sys.stdin.buffer.read(65536):
                pass

    except (ValueError, OSError, tarfile.TarError,
            subprocess.CalledProcessError):
        print("Committed source qualification failed")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
