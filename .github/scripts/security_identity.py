"""CI-only Trivy database and scan identity verification."""

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(path):
    require(
        path.is_file() and not path.is_symlink(),
        "Invalid fingerprint input",
    )
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    require(
        path.is_file() and not path.is_symlink(),
        "Invalid JSON input",
    )
    value = json.loads(path.read_text(encoding="utf-8"))
    require(isinstance(value, dict), "Expected JSON object")
    return value


def timestamp(value):
    require(isinstance(value, str), "Invalid database timestamp")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.tzinfo is not None, "Missing timestamp timezone")
    return result.astimezone(timezone.utc)


def database_identity(root):
    db_dir = root / "cache" / "db"
    database = db_dir / "trivy.db"
    metadata_file = db_dir / "metadata.json"

    metadata = read_json(metadata_file)

    require(
        type(metadata.get("Version")) is int
        and metadata["Version"] == 2,
        "Unsupported vulnerability database schema",
    )

    updated = timestamp(metadata["UpdatedAt"])
    next_update = timestamp(metadata["NextUpdate"])
    now = datetime.now(timezone.utc)

    age = (now - updated).total_seconds()

    require(0 <= age <= 86400, "Database age outside policy")
    require(now < next_update, "Database next-update deadline exceeded")

    identity = {
        "schema": metadata["Version"],
        "updated": updated.isoformat(),
        "next_update": next_update.isoformat(),
        "database_sha256": fingerprint(database),
        "metadata_sha256": fingerprint(metadata_file),
    }

    print(f"Database age: {age / 3600:.3f} hours")
    print(f"Database updated: {identity['updated']}")
    print(f"Database next update: {identity['next_update']}")
    print(f"Database SHA-256: {identity['database_sha256']}")
    print("Database freshness: PASS")

    return identity


def verify_report(root, image_id):
    require(
        re.fullmatch(r"sha256:[0-9a-f]{64}", image_id) is not None,
        "Invalid expected image identity",
    )

    path = root / "discovery.json"
    report = read_json(path)

    require(
        type(report.get("SchemaVersion")) is int
        and report["SchemaVersion"] == 2,
        "Invalid report schema",
    )
    require(
        report.get("ArtifactType") == "container_image",
        "Unexpected artifact type",
    )
    require(
        report["Metadata"]["ImageID"] == image_id,
        "Scan report image identity mismatch",
    )

    results = report.get("Results")
    require(
        isinstance(results, list)
        and results
        and all(isinstance(item, dict) for item in results),
        "Invalid or incomplete scan results",
    )
    require(
        any(item.get("Class") == "os-pkgs" for item in results),
        "Missing OS package assessment",
    )

    print(f"Verified report image ID: {image_id}")
    print(f"Discovery report SHA-256: {fingerprint(path)}")
    print(f"Scan result groups: {len(results)}")
    print("Discovery report identity: PASS")


def main():
    try:
        mode = sys.argv[1]
        root = Path(sys.argv[2])
        snapshot = root / "database-identity.json"

        if mode == "snapshot":
            identity = database_identity(root)
            with snapshot.open("x", encoding="utf-8") as stream:
                json.dump(identity, stream, sort_keys=True)
            print("Database identity snapshot: PASS")

        elif mode == "verify":
            require(
                database_identity(root) == read_json(snapshot),
                "Database identity changed",
            )
            print("Database identity unchanged: PASS")

        elif mode == "report":
            verify_report(root, sys.argv[3])

        else:
            raise ValueError("Unsupported verification mode")

    except (OSError, ValueError, KeyError, TypeError, IndexError):
        print("Security identity verification failed; raw details withheld")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
