"""Enforce the CI vulnerability policy on the validated Trivy discovery report."""

import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

from security_identity import (
    fingerprint,
    read_json,
    require,
    validate_image_report,
    verify_database,
)


SEVERITIES = ("UNKNOWN", "LOW", "MEDIUM", "HIGH", "CRITICAL")
BLOCKING = ("HIGH", "CRITICAL")
BLOCKING_EXIT_CODE = 42


def summarize_findings(results):
    counts = Counter()
    blocking = Counter()
    for result in results:
        group = tuple(result.get(key) for key in ("Target", "Class", "Type"))
        require(
            all(isinstance(value, str) and value.strip() for value in group),
            "Invalid vulnerability result identity",
        )
        require(result.get("ExperimentalModifiedFindings", []) == [], "Unexpected modified findings")
        vulnerabilities = result.get("Vulnerabilities", [])
        require(isinstance(vulnerabilities, list), "Invalid vulnerability list")
        for record in vulnerabilities:
            require(isinstance(record, dict), "Invalid vulnerability record")
            severity = record.get("Severity")
            require(severity in SEVERITIES, "Invalid vulnerability severity")
            for key in ("VulnerabilityID", "PkgName", "InstalledVersion"):
                value = record.get(key)
                require(isinstance(value, str) and value.strip(), "Invalid vulnerability identity")
            require(isinstance(record.get("FixedVersion", ""), str), "Invalid fixed version")

            counts[severity] += 1
            if severity in BLOCKING:
                # Retain result location, the full record, and duplicate multiplicity.
                blocking[group, json.dumps(record, sort_keys=True)] += 1
    return counts, blocking


def verify_local_image(image_id):
    inspected = subprocess.run(
        ["docker", "image", "inspect", image_id, "--format", "{{.Id}}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=True,
        timeout=15,
    )
    require(inspected.stdout.strip() == image_id.encode("ascii"), "Local image identity mismatch")


def convert_report(scanner, root, discovery_path, filtered_path):
    require(
        not any(key.startswith("TRIVY_") for key in os.environ),
        "Unexpected Trivy environment override",
    )
    config = root / "trivy.yaml"
    ignore = root / "trivy.ignore"
    for path, expected in ((config, b"{}\n"), (ignore, b"")):
        require(
            path.is_file() and not path.is_symlink() and path.read_bytes() == expected,
            "Invalid Trivy configuration or ignore file",
        )
    require(
        not filtered_path.exists() and not filtered_path.is_symlink(),
        "Unexpected existing filtered report",
    )

    with (root / "policy.log").open("xb") as log:
        result = subprocess.run(
            [
                str(scanner), "--config", str(config), "convert",
                "--cache-dir", str(root / "cache"),
                "--ignorefile", str(ignore),
                "--severity", ",".join(BLOCKING),
                "--exit-code", str(BLOCKING_EXIT_CODE),
                "--format", "json", "--output", str(filtered_path),
                str(discovery_path),
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
            timeout=60,
        )
    return result.returncode


def evaluate(root, scanner, image_id):
    """Return the strict exit code and a verdict only for reconciled evidence."""
    phase = "input verification"
    try:
        discovery_path = root / "discovery.json"
        filtered_path = root / "blocking.json"
        snapshot = read_json(root / "discovery-identity.json")
        digest = snapshot["sha256"]
        require(
            snapshot["image_id"] == image_id and isinstance(digest, str),
            "Discovery identity snapshot mismatch",
        )
        report = read_json(discovery_path, digest)
        discovery = validate_image_report(report, image_id)
        counts, expected = summarize_findings(discovery)
        verify_local_image(image_id)
        database = verify_database(root)

        phase = "Trivy conversion"
        status = convert_report(scanner, root, discovery_path, filtered_path)
        if status not in (0, BLOCKING_EXIT_CODE):
            print(f"Security gate infrastructure failure (Trivy exit code {status})")
            return 1, None

        phase = "evidence reconciliation"
        filtered = validate_image_report(read_json(filtered_path), image_id)
        filtered_counts, actual = summarize_findings(filtered)
        require(
            all(severity in BLOCKING for severity in filtered_counts),
            "Unexpected severity in blocking report",
        )
        require(actual == expected, "Blocking findings differ from discovery")
        require(
            status == (BLOCKING_EXIT_CODE if expected else 0),
            "Trivy exit code conflicts with reconciled findings",
        )
        require(fingerprint(discovery_path) == digest, "Discovery report changed")
        require(verify_database(root) == database, "Database changed during evaluation")
        verify_local_image(image_id)
    except (
        OSError, ValueError, KeyError, TypeError, IndexError, RecursionError,
        subprocess.SubprocessError,
    ):
        print(f"Security gate failed during {phase}; raw details withheld")
        return 1, None

    verdict = {
        "image_id": report["Metadata"]["ImageID"],
        "counts": {name: counts[name] for name in SEVERITIES},
    }
    print("Discovery report, database, and image identity unchanged: PASS")
    print("Blocking findings reconciliation: PASS")
    print("Vulnerability records " + " ".join(f"{name}={counts[name]}" for name in SEVERITIES))
    if counts["UNKNOWN"]:
        print("UNKNOWN severity requires classification")
    if expected:
        print("Security gate blocked by HIGH or CRITICAL vulnerabilities (exit code 42)")
        return BLOCKING_EXIT_CODE, verdict
    if counts["UNKNOWN"]:
        print("Security gate failed because UNKNOWN severity is unresolved")
        return 1, verdict
    print("Security gate: PASS")
    return 0, verdict


def main():
    try:
        root, scanner = map(Path, sys.argv[1:3])
        image_id = sys.argv[3]
    except (IndexError, ValueError):
        print("Security gate failed during input verification; raw details withheld")
        return 1
    status, _ = evaluate(root, scanner, image_id)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
