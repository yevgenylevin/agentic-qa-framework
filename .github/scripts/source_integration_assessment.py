"""Interpret a strict vulnerability verdict for routine source CI."""

import os
import re
import sys
from pathlib import Path

import security_policy as policy
from security_identity import require


def assess(status, verdict, image_id, controls_passed, summary_path):
    require(type(status) is int, "Invalid strict exit code")
    require(
        isinstance(verdict, dict) and set(verdict) == {"image_id", "counts"},
        "Missing or malformed strict verdict",
    )
    require(
        re.fullmatch(r"sha256:[a-f0-9]{64}", image_id) is not None
        and verdict["image_id"] == image_id,
        "Strict verdict image identity mismatch",
    )
    counts = verdict["counts"]
    require(
        isinstance(counts, dict) and set(counts) == set(policy.SEVERITIES)
        and all(type(count) is int and count >= 0 for count in counts.values()),
        "Invalid strict verdict counts",
    )

    has_blockers = any(counts[name] for name in policy.BLOCKING)
    has_unknown = counts["UNKNOWN"] > 0
    if has_blockers:
        expected = policy.BLOCKING_EXIT_CODE
        strict_verdict = "Verified HIGH or CRITICAL findings"
    elif has_unknown:
        expected = 1
        strict_verdict = "Unresolved UNKNOWN findings"
    else:
        expected = 0
        strict_verdict = "Verified nonblocking"
    require(status == expected, "Strict exit code conflicts with verified counts")

    eligible = controls_passed and not has_unknown and status in (0, policy.BLOCKING_EXIT_CODE)
    source_verdict = "Accepted" if eligible else "Rejected"
    acceptance = "Blocked" if status != 0 else "Requires independent strict acceptance"
    controls = "Passed" if controls_passed else "Failed or incomplete"
    severity_counts = " ".join(f"{name}={counts[name]}" for name in policy.SEVERITIES)
    if status != 0:
        print(f"::warning title=Image security acceptance blocked::{strict_verdict} "
              f"(strict exit code {status}). {severity_counts}")

    with summary_path.open("a", encoding="utf-8") as summary:
        summary.write(
            "### Source integration security assessment\n\n"
            f"- Assessed image `{image_id}`\n"
            f"- Validated severity counts `{severity_counts}`\n"
            f"- Strict policy verdict **{strict_verdict}** (exit code `{status}`)\n"
            f"- Controlled security qualification **{controls}**\n"
            f"- Source integration security evidence **{source_verdict}**\n"
            f"- Unconditional image security acceptance **{acceptance}**\n"
        )
    print(f"Source integration security evidence: {source_verdict}")
    return 0 if eligible else 1


def main():
    try:
        root, scanner = map(Path, sys.argv[1:3])
        image_id = sys.argv[3]
        status, verdict = policy.evaluate(root, scanner, image_id)
        return assess(
            status, verdict, image_id,
            os.environ.get("QA_SECURITY_CONTROLS_OUTCOME") == "success",
            Path(os.environ["GITHUB_STEP_SUMMARY"]),
        )
    except (OSError, ValueError, KeyError, TypeError, IndexError, RecursionError):
        print("Source integration security assessment failed; raw details withheld")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
