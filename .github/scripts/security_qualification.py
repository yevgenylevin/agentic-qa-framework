"""Qualify the CI security gate with isolated fixtures and controlled failures."""

import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

import security_identity as identity
import security_policy as policy


DATABASE = Path("cache/db/trivy.db")
METADATA = DATABASE.with_name("metadata.json")
DISCOVERY = Path("discovery.json")
DISCOVERY_IDENTITY = Path("discovery-identity.json")
PRODUCTION_EVIDENCE = (
    DATABASE, METADATA, DISCOVERY, DISCOVERY_IDENTITY, Path("database-identity.json"),
)


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def configure_scanner(root):
    (root / "trivy.yaml").write_bytes(b"{}\n")
    (root / "trivy.ignore").touch()


def fixture(root, image_id, severities=()):
    (root / DATABASE.parent).mkdir(parents=True)
    configure_scanner(root)
    (root / DATABASE).write_bytes(b"synthetic database bytes")
    now = datetime.now(timezone.utc)
    write_json(root / METADATA, {
        "Version": 2, "UpdatedAt": (now - timedelta(hours=2)).isoformat(),
        "NextUpdate": (now + timedelta(hours=2)).isoformat(),
    })
    package_uid = "qa-fixture-package"
    vulnerabilities = []
    for index, severity in enumerate(severities, start=1):
        row = {
            "VulnerabilityID": f"CVE-2099-{index:04d}",
            "PkgID": "qa-fixture@1", "PkgName": "qa-fixture",
            "PkgIdentifier": {"UID": package_uid},
            "InstalledVersion": "1", "Severity": severity,
        }
        if severity == "CRITICAL":
            row["FixedVersion"] = "2"
        vulnerabilities.append(row)
    write_json(root / DISCOVERY, {
        "SchemaVersion": 2, "ArtifactName": "synthetic-qualification",
        "ArtifactType": "container_image", "Metadata": {"ImageID": image_id},
        "Results": [{
            "Target": "synthetic-os", "Class": "os-pkgs", "Type": "ubuntu",
            "Packages": [{
                "ID": "qa-fixture@1", "Name": "qa-fixture", "Version": "1",
                "Identifier": {"UID": package_uid},
            }],
            "Vulnerabilities": vulnerabilities,
        }],
    })
    with redirect_stdout(StringIO()):
        write_json(root / "database-identity.json", identity.database_identity(root))
        identity.snapshot_discovery(root, image_id)


def check_policy(name, mode, root, scanner, image_id, expected, marker, counts=None):
    with redirect_stdout(StringIO()) as output:
        with patch.object(sys, "argv", [policy.__file__, str(root), str(scanner), image_id]):
            actual = policy.main()
    print(f"{name} [{mode}] expected={expected} actual={actual}")
    lines = output.getvalue().splitlines()
    identity.require(actual == expected and marker in lines, "Unexpected policy outcome")
    if counts is not None:
        summary = " ".join(f"{key}={counts[key]}" for key in policy.SEVERITIES)
        identity.require(f"Vulnerability records {summary}" in lines, "Unexpected severity counts")
        identity.require("Blocking findings reconciliation: PASS" in lines, "Missing reconciliation")
        print(f"{name} [{mode}] {summary}")


def qualify_conversion(root, scanner, image_id):
    cases = (
        ("nonblocking", ("LOW", "MEDIUM"), 0, "Security gate: PASS"),
        ("high-critical", ("HIGH", "CRITICAL"), 42,
         "Security gate blocked by HIGH or CRITICAL vulnerabilities (exit code 42)"),
        ("unknown-only", ("UNKNOWN",), 1,
         "Security gate failed because UNKNOWN severity is unresolved"),
        ("unknown-and-blockers", ("UNKNOWN", "HIGH", "CRITICAL"), 42,
         "UNKNOWN severity requires classification"),
    )
    for name, severities, expected, marker in cases:
        case_root = root / name
        fixture(case_root, image_id, severities)
        check_policy(name, "Trivy convert, synthetic report", case_root, scanner, image_id,
                     expected, marker, Counter(severities))


def qualify_database_inputs(root, scanner, image_id):
    now = datetime.now(timezone.utc)
    age_error = "Database age outside policy"
    change_error = "Database identity changed"
    cases = (
        ("stale-database", {"UpdatedAt": (now - timedelta(hours=25)).isoformat()}, age_error),
        ("future-database", {"UpdatedAt": (now + timedelta(hours=1)).isoformat()}, age_error),
        ("expired-next-update", {"NextUpdate": (now - timedelta(hours=1)).isoformat()},
         "Database next-update deadline exceeded"),
        ("invalid-database-schema", {"Version": 3}, "Unsupported vulnerability database schema"),
        ("changed-database-fingerprint", {}, change_error),
        ("changed-metadata-fingerprint", {}, change_error),
    )
    for name, updates, reason in cases:
        case_root = root / name
        fixture(case_root, image_id)
        metadata = case_root / METADATA
        if updates:
            write_json(metadata, identity.read_json(metadata) | updates)
        elif name == "changed-database-fingerprint":
            (case_root / DATABASE).write_bytes(b"changed synthetic database")
        else:
            metadata.write_bytes(metadata.read_bytes() + b"\n")

        # Check the precise validator rejection as well as the gate disposition.
        with redirect_stdout(StringIO()):
            try:
                identity.verify_database(case_root)
            except ValueError as error:
                identity.require(str(error) == reason, "Unexpected database rejection")
            else:
                raise ValueError("Database control was accepted")
        check_policy(name, "synthetic input, no scanner", case_root, scanner, image_id, 1,
                     "Security gate failed during input verification; raw details withheld")


def qualify_discovery_inputs(root, scanner, image_id):
    for name in ("changed-discovery", "malformed-discovery", "wrong-report-image"):
        case_root = root / name
        fixture(case_root, image_id)
        discovery = case_root / DISCOVERY
        if name == "changed-discovery":
            discovery.write_bytes(discovery.read_bytes() + b"\n")
        else:
            if name == "malformed-discovery":
                discovery.write_bytes(b"{")
            else:
                report = identity.read_json(discovery)
                report["Metadata"]["ImageID"] = "sha256:" + "0" * 64
                identity.require(report["Metadata"]["ImageID"] != image_id, "Conflicting fixture ID")
                write_json(discovery, report)
            # Use matching fixture hashes so validation reaches the invalid content.
            write_json(case_root / DISCOVERY_IDENTITY, {
                "image_id": image_id, "sha256": identity.fingerprint(discovery),
            })
        check_policy(name, "synthetic input, no scanner", case_root, scanner, image_id, 1,
                     "Security gate failed during input verification; raw details withheld")


def qualify_conversion_failures(root, scanner, image_id):
    cases = (
        ("scanner-error", 17, "Security gate infrastructure failure (Trivy exit code 17)"),
        ("inconsistent-conversion", 42,
         "Security gate failed during evidence reconciliation; raw details withheld"),
    )
    for name, status, marker in cases:
        case_root = root / name
        fixture(case_root, image_id, ("HIGH", "CRITICAL"))
        if name == "inconsistent-conversion":
            # Return a blocking status but omit the unfixed HIGH record.
            report = identity.read_json(case_root / DISCOVERY)
            report["Results"][0]["Vulnerabilities"].pop(0)
            write_json(case_root / "blocking.json", report)
        with patch.object(policy, "convert_report", return_value=status) as converter:
            check_policy(name, "mocked converter", case_root, scanner, image_id, 1, marker)
            identity.require(converter.call_count == 1, "Converter control did not run once")


def qualify_archive_checksum(root):
    root.mkdir()
    archive = root / "fixture.tar.gz"
    archive.write_bytes(b"synthetic archive bytes")
    check_line = f"{identity.fingerprint(archive)}  {archive.name}\n".encode("ascii")
    command = ["sha256sum", "--check", "--strict", "--status"]
    for name, expected in (("archive-checksum-match", 0), ("archive-checksum-mismatch", 1)):
        if expected == 1:
            archive.write_bytes(b"changed synthetic archive bytes")
        result = subprocess.run(
            command, cwd=root, input=check_line, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, check=False, timeout=10,
        )
        print(f"{name} [sha256sum, synthetic archive] expected={expected} actual={result.returncode}")
        identity.require(result.returncode == expected, "Unexpected checksum outcome")


def qualify_missing_image(root, scanner, production):
    (root / DATABASE.parent).mkdir(parents=True)
    configure_scanner(root)
    for path in (DATABASE, METADATA):
        shutil.copyfile(production / path, root / path)
    with redirect_stdout(StringIO()):
        identity.verify_database(production)
        copied = identity.database_identity(root)
        identity.require(copied == identity.read_json(production / "database-identity.json"),
                         "Missing-image control database copy differs")

    missing = f"qa-security-missing:{uuid4().hex}"
    probe = subprocess.run(
        ["docker", "image", "inspect", missing], stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE, check=False, timeout=10,
    )
    identity.require(probe.returncode == 1 and b"no such image" in probe.stderr.lower(),
                     "Local Docker did not confirm that the image is absent")
    report = root / "missing.json"
    log = root / "missing.log"
    with log.open("xb") as diagnostics:
        result = subprocess.run(
            [
                str(scanner), "--config", str(root / "trivy.yaml"), "image",
                "--cache-dir", str(root / "cache"), "--ignorefile", str(root / "trivy.ignore"),
                "--image-src", "docker", "--platform", "linux/amd64", "--scanners", "vuln",
                "--skip-db-update", "--skip-java-db-update", "--offline-scan", "--disable-telemetry",
                "--skip-version-check", "--no-progress", "--timeout", "30s",
                "--exit-code", "0", "--format", "json", "--output", str(report), missing,
            ],
            stdout=diagnostics, stderr=subprocess.STDOUT, check=False, timeout=45,
        )
    print(f"missing-image [Trivy scan, local Docker only] expected=nonzero actual={result.returncode}")
    with log.open("rb") as diagnostics:
        message = diagnostics.read(65536).lower()
    identity.require(result.returncode > 0 and b"no such image" in message
                     and missing.encode("ascii") in message, "Expected missing-image scan error")
    identity.require(not report.is_symlink() and
                     (not report.exists() or (report.is_file() and report.stat().st_size == 0)),
                     "Unexpected report from missing-image scan")
    print("missing-image no successful report: PASS")


def main():
    phase = "setup"
    try:
        workspace, production, scanner = map(Path, sys.argv[1:4])
        image_id = sys.argv[4]
        identity.require(not any(key.startswith("TRIVY_") for key in os.environ),
                         "Unexpected Trivy environment override")
        before = [identity.fingerprint(production / path) for path in PRODUCTION_EVIDENCE]
        policy.verify_local_image(image_id)
        try:
            with TemporaryDirectory(prefix="qa-security-qualification-", dir=workspace) as directory:
                root = Path(directory)
                phase = "synthetic conversion"
                qualify_conversion(root, scanner, image_id)
                phase = "synthetic input rejection"
                qualify_database_inputs(root, scanner, image_id)
                qualify_discovery_inputs(root, scanner, image_id)
                phase = "mocked conversion failure"
                qualify_conversion_failures(root, scanner, image_id)
                phase = "archive checksum"
                qualify_archive_checksum(root / "archive")
                phase = "missing-image scan"
                qualify_missing_image(root / "missing-image", scanner, production)
        finally:
            after = [identity.fingerprint(production / path) for path in PRODUCTION_EVIDENCE]
            identity.require(before == after, "Production evidence changed")
            policy.verify_local_image(image_id)
            print("Production discovery, database, and image identity preservation: PASS")
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.SubprocessError):
        print(f"Controlled security qualification failed during {phase}; raw details withheld")
        return 1
    print("Controlled security qualification: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
