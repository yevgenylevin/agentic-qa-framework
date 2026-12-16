import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from exercises.diagnostics import report_retention, report_storage
from exercises.diagnostics.context import new_identity
from exercises.diagnostics.report_retention import cleanup_reports
from exercises.diagnostics.report_storage import ReportStorageError, RunReportStorage
from exercises.diagnostics.reporting import ReportIssue, SafeRunReport


PUBLISHED = datetime(2026, 12, 1, tzinfo=UTC)
EXPIRED = PUBLISHED + timedelta(days=8)
REPOSITORY = Path(__file__).resolve().parents[1]


def publish(checkout, monkeypatch, *, issues=(), published_at=PUBLISHED, with_evidence=False):
    monkeypatch.setattr(report_storage, "_publication_time", lambda: published_at)
    run_id = new_identity()
    with RunReportStorage.allocate(checkout, run_id) as storage:
        storage.publish(SafeRunReport(run_id, issues=issues), failure_evidence=with_evidence)
    return checkout / ".qa-reports" / run_id.hex


def test_dry_run_then_expire_at_exact_seven_day_boundary(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch)
    marker = json.loads((run / "publication.json").read_bytes())
    assert marker["published_at"] == "2026-12-01T00:00:00Z"
    before = {path.name: path.read_bytes() for path in run.iterdir()}
    boundary = PUBLISHED + timedelta(days=7)
    assert cleanup_reports(tmp_path, now=boundary - timedelta(microseconds=1)).preserved == 1
    assert cleanup_reports(tmp_path, now=boundary).eligible == 1
    assert {path.name: path.read_bytes() for path in run.iterdir()} == before
    result = cleanup_reports(tmp_path, now=boundary, apply=True)
    assert result.removed == 1 and result.failed == 0
    assert not run.exists() and run.parent.is_dir()


def test_manifest_versions_coexist_and_both_expire(tmp_path, monkeypatch):
    original = publish(tmp_path, monkeypatch)
    original_marker = (original / "publication.json").read_bytes()
    attached = publish(tmp_path, monkeypatch, with_evidence=True)
    assert (original / "publication.json").read_bytes() == original_marker
    assert json.loads(original_marker)["storage_version"] == 1
    marker = json.loads((attached / "publication.json").read_bytes())
    assert marker == {
        "storage_version": 2,
        "run_id": attached.name,
        "published_at": "2026-12-01T00:00:00Z",
        "artifacts": {
            filename: hashlib.sha256((attached / filename).read_bytes()).hexdigest()
            for filename in ("report.json", "failure-evidence.json")
        },
    }
    assert cleanup_reports(tmp_path, now=EXPIRED).eligible == 2
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).removed == 2


@pytest.mark.parametrize("change", ["extra", "missing", "v1_extra", "manifest_path", "extra_field", "wrong_digest"])
def test_preserves_unapproved_or_unbound_attachments(tmp_path, monkeypatch, change):
    run = publish(tmp_path, monkeypatch, with_evidence=change != "v1_extra")
    if change == "extra":
        (run / "anything.txt").write_text("unexpected", encoding="utf-8")
    elif change == "missing":
        (run / "failure-evidence.json").unlink()
    elif change == "v1_extra":
        (run / "failure-evidence.json").write_bytes(b"{}")
    else:
        path = run / "publication.json"
        marker = json.loads(path.read_bytes())
        if change == "manifest_path":
            marker["artifacts"]["../unowned.json"] = marker["artifacts"].pop("failure-evidence.json")
        elif change == "extra_field":
            marker["unexpected"] = False
        else:
            marker["artifacts"]["failure-evidence.json"] = "f" * 64
        path.write_bytes(report_storage._json_bytes(marker))
    before = {path.name: path.read_bytes() for path in run.iterdir()}
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1
    assert {path.name: path.read_bytes() for path in run.iterdir()} == before


def test_cleanup_preserves_modified_attachment_without_echoing_contents(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch, with_evidence=True, published_at=datetime(2000, 1, 1, tzinfo=UTC))
    sentinel = secrets.token_hex(24)
    (run / "failure-evidence.json").write_text(sentinel, encoding="utf-8")
    observed = _cli(tmp_path, "--apply")
    if sentinel in observed.stdout or sentinel in observed.stderr:
        pytest.fail("Cleanup output disclosed attachment data", pytrace=False)
    assert observed.returncode == 0 and json.loads(observed.stdout)["preserved"] == 1
    assert (run / "publication.json").is_file()


def test_attachment_removal_invalidates_manifest_before_payloads(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch, with_evidence=True)
    unlink = report_storage._Directory.unlink

    def fail_attachment(self, name):
        if name == "failure-evidence.json":
            assert not (run / "publication.json").exists()
            raise OSError("controlled attachment removal failure")
        return unlink(self, name)

    monkeypatch.setattr(report_storage._Directory, "unlink", fail_attachment)
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).failed == 1
    assert {item.name for item in run.iterdir()} == {"owner.json", "report.json", "failure-evidence.json"}
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1


def test_active_controller_defers_cleanup(tmp_path, monkeypatch):
    old = publish(tmp_path, monkeypatch)
    now = PUBLISHED + timedelta(days=8)
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        assert cleanup_reports(tmp_path, now=now, apply=True).status == "busy"
        storage.publish(SafeRunReport(run_id))
        assert cleanup_reports(tmp_path, now=now, apply=True).status == "busy"
        assert old.is_dir()
    assert cleanup_reports(tmp_path, now=now, apply=True).removed == 2


@pytest.mark.parametrize("issues", [(), (ReportIssue.SESSION_ERROR,)])
def test_report_outcome_does_not_control_expiration(tmp_path, monkeypatch, issues):
    run = publish(tmp_path, monkeypatch, issues=issues)
    data = json.loads((run / "report.json").read_bytes())
    assert not data["complete"]
    assert data["outcome"] == ("failed" if issues else "unknown")
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).removed == 1


@pytest.mark.parametrize("modification", [
    {"published_at": "2027-01-01T00:00:00Z"},
    {"published_at": "2026-02-30T00:00:00Z"},
    {"published_at": "2026-12-01T00:00:00+00:00"},
    {"published_at": "2026-12-01T00:00:00.001Z"},
    {"storage_version": 2}, {"storage_version": True}, {"run_id": "other"},
    {"report_sha256": "0" * 64}, {"other": "unexpected"},
])
def test_invalid_or_future_publication_metadata_is_preserved(tmp_path, monkeypatch, modification):
    run = publish(tmp_path, monkeypatch)
    marker = run / "publication.json"
    marker.write_bytes(report_storage._json_bytes(json.loads(marker.read_bytes()) | modification))
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1
    assert (run / "report.json").is_file()


@pytest.mark.parametrize("change", ["malformed_owner", "unsupported_owner", "malformed_publication",
                                   "legacy", "missing_report", "extra_file", "nested", "changed_report"])
def test_preserves_uncertain_or_unexpected_candidates(tmp_path, monkeypatch, change):
    run = publish(tmp_path, monkeypatch)
    if change == "malformed_owner":
        (run / "owner.json").write_bytes(b"invalid")
    elif change == "unsupported_owner":
        (run / "owner.json").write_bytes(report_storage._json_bytes({"run_id": run.name, "storage_version": 2}))
    elif change == "malformed_publication":
        (run / "publication.json").write_bytes(b"{")
    elif change == "legacy":
        (run / "publication.json").unlink()
        os.utime(run, (0, 0))
    elif change == "missing_report":
        (run / "report.json").unlink()
    elif change == "extra_file":
        (run / "unexpected.txt").write_bytes(b"preserve me")
    elif change == "nested":
        (run / "extra").mkdir()
    else:
        (run / "report.json").write_bytes(b"changed after publication")
    before = {child.name for child in run.iterdir()}
    result = cleanup_reports(tmp_path, now=EXPIRED, apply=True)
    assert result.preserved == 1 and result.removed == 0
    assert {child.name for child in run.iterdir()} == before


def test_legacy_root_without_coordination_file_is_inspection_only(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch)
    (run / "publication.json").unlink()
    (run.parent / "coordination.lock").unlink()
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).status == "unavailable"
    assert (run / "report.json").is_file()
    assert not (run.parent / "coordination.lock").exists()


def test_preserves_unrecognized_directories_and_other_roots(tmp_path, monkeypatch):
    eligible = publish(tmp_path, monkeypatch)
    unrecognized = eligible.parent / "other"
    unrecognized.mkdir()
    for path in (unrecognized / "note.txt", tmp_path / "ordinary.tmp"):
        path.write_bytes(b"preserve me")
    gad = tmp_path / ".gad-recovery"
    gad.mkdir()
    (gad / "record.json").write_bytes(b"preserve me")
    result = cleanup_reports(tmp_path, now=EXPIRED, apply=True)
    assert result.removed == 1 and result.preserved == 1
    assert [path.read_bytes() for path in (unrecognized / "note.txt", tmp_path / "ordinary.tmp", gad / "record.json")] == [
        b"preserve me", b"preserve me", b"preserve me",
    ]
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).removed == 0


def test_missing_or_unowned_root_is_never_initialized(tmp_path):
    assert cleanup_reports(tmp_path, apply=True).status == "absent"
    root = tmp_path / ".qa-reports"
    root.mkdir()
    assert cleanup_reports(tmp_path, apply=True).status == "unavailable"
    assert list(root.iterdir()) == []


@pytest.mark.parametrize("form", ["file_symlink", "hardlink", "directory_link"])
def test_preserves_linked_candidates(tmp_path, monkeypatch, form):
    run = publish(tmp_path, monkeypatch)
    original = tmp_path / "unrelated.json"
    original.write_bytes((run / "report.json").read_bytes())
    if form == "hardlink":
        (run / "report.json").unlink()
        os.link(original, run / "report.json")
    elif form == "file_symlink":
        (run / "report.json").unlink()
        try:
            (run / "report.json").symlink_to(original)
        except OSError:
            pytest.skip("File symlinks unavailable")
    else:
        target = tmp_path / "outside"
        target.mkdir()
        (target / "preserve.txt").write_bytes(b"preserve me")
        linked = run.parent / new_identity().hex
        if os.name == "nt":
            probe = subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(linked), str(target)],
                                   capture_output=True, timeout=15)
            if probe.returncode:
                pytest.skip("Creating a junction is unavailable")
        else:
            linked.symlink_to(target, target_is_directory=True)
        try:
            assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1
            assert (target / "preserve.txt").read_bytes() == b"preserve me"
        finally:
            linked.rmdir() if os.name == "nt" else linked.unlink()
        return
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1
    assert original.is_file()


def test_partial_removal_stops_and_loses_future_eligibility(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch)
    unlink = report_storage._Directory.unlink

    def fail_unlink(self, name):
        if name == "report.json":
            raise OSError("controlled unlink failure")
        return unlink(self, name)

    monkeypatch.setattr(report_storage._Directory, "unlink", fail_unlink)
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).failed == 1
    assert {child.name for child in run.iterdir()} == {"owner.json", "report.json"}
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1


def test_file_identity_substitution_stops_before_unlink(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch)
    original = report_retention._remove_run
    payload = (run / "report.json").read_bytes()

    def replace_file(directory, evidence, lock):
        current = run / "report.json"
        replaced = tmp_path / "original.json"
        current.rename(replaced)
        fd = os.open(current, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0), 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
        return original(directory, evidence, lock)

    monkeypatch.setattr(report_retention, "_remove_run", replace_file)
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).failed == 1
    assert {child.name for child in run.iterdir()} == {"owner.json", "publication.json", "report.json"}


def test_directory_relocation_is_refused_or_detected(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch)
    moved = run.with_name("moved")
    remove = report_retention._remove_run

    def relocate(directory, evidence, lock):
        try:
            run.rename(moved)
        except PermissionError:
            if os.name != "nt":
                raise
            return remove(directory, evidence, lock)
        run.mkdir(mode=0o700)
        (run / "unrelated.txt").write_bytes(b"preserve me")
        return remove(directory, evidence, lock)

    monkeypatch.setattr(report_retention, "_remove_run", relocate)
    result = cleanup_reports(tmp_path, now=EXPIRED, apply=True)
    if moved.exists():
        assert result.failed == 1
        assert (moved / "publication.json").exists()
        assert (run / "unrelated.txt").read_bytes() == b"preserve me"
    else:
        assert os.name == "nt" and result.removed == 1


def test_report_without_finalization_record_remains_incomplete(tmp_path, monkeypatch):
    link = report_storage._Directory.link

    def fail_marker(self, source, destination):
        if destination == "publication.json":
            raise OSError("controlled finalization failure")
        return link(self, source, destination)

    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        monkeypatch.setattr(report_storage._Directory, "link", fail_marker)
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id))
    assert cleanup_reports(tmp_path, now=EXPIRED, apply=True).preserved == 1
    assert (tmp_path / ".qa-reports" / run_id.hex / "report.json").is_file()


def _child_env():
    return os.environ | {"PYTHONPATH": str(REPOSITORY)}


def _cli(checkout, *args):
    return subprocess.run(
        [sys._base_executable, "-B", "-m", "exercises.diagnostics.report_retention", *args], cwd=checkout,
        env=_child_env(), capture_output=True, text=True, timeout=20,
    )


def _wait_ready(process, checkout):
    deadline = time.monotonic() + 15
    while not (checkout / "ready").is_file():
        if process.poll() is not None or time.monotonic() >= deadline:
            pytest.fail("The isolated process did not establish coordination", pytrace=False)
        time.sleep(0.02)


PAUSE_CHILD = """
from pathlib import Path
from time import monotonic, sleep

def pause():
    Path('ready').touch()
    deadline = monotonic() + 25
    while not Path('release').exists():
        if monotonic() >= deadline:
            raise RuntimeError('controlled test timeout')
        sleep(0.02)
"""


def test_cleanup_cli_outputs_only_bounded_counts(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch, published_at=datetime(2000, 1, 1, tzinfo=UTC))
    sentinel = secrets.token_hex(24)
    private_dir = run.parent / sentinel
    private_dir.mkdir()
    (private_dir / "notes").write_text(sentinel, encoding="utf-8")
    before = {child.name: child.read_bytes() for child in run.iterdir()}
    for options in ((), ("--dry-run",), ("--app",), (f"--{sentinel}",)):
        observed = _cli(tmp_path, *options)
        if sentinel in observed.stdout or sentinel in observed.stderr:
            pytest.fail("Cleanup output disclosed unowned data", pytrace=False)
        if options not in ((), ("--dry-run",)):
            assert observed.returncode == 2
        else:
            assert observed.returncode == 0
            assert json.loads(observed.stdout) == {
                "status": "ok", "eligible": 1, "preserved": 1, "removed": 0, "failed": 0,
            }
        assert {child.name: child.read_bytes() for child in run.iterdir()} == before
    applied = _cli(tmp_path, "--apply")
    assert applied.returncode == 0 and json.loads(applied.stdout)["removed"] == 1
    assert not run.exists() and private_dir.is_dir()


def test_terminated_controller_releases_lock_and_preserves_incomplete_run(tmp_path):
    script = PAUSE_CHILD + """
from datetime import UTC, datetime
from exercises.diagnostics.context import new_identity
from exercises.diagnostics import report_storage
from exercises.diagnostics.reporting import SafeRunReport

report_storage._publication_time = lambda: datetime(2000, 1, 1, tzinfo=UTC)
run_id = new_identity()
with report_storage.RunReportStorage.allocate(Path.cwd(), run_id) as finalized:
    finalized.publish(SafeRunReport(run_id))

original = report_storage._Directory.link
def hold_publication(directory, staged, name):
    if name == 'publication.json':
        pause()
    return original(directory, staged, name)

report_storage._Directory.link = hold_publication
unfinished_id = new_identity()
with report_storage.RunReportStorage.allocate(Path.cwd(), unfinished_id) as unfinished:
    unfinished.publish(SafeRunReport(unfinished_id), failure_evidence=True)
"""
    with subprocess.Popen([sys._base_executable, "-B", "-c", script], cwd=tmp_path, env=_child_env(),
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as publisher:
        try:
            _wait_ready(publisher, tmp_path)
            busy = _cli(tmp_path, "--apply")
            assert busy.returncode == 1 and json.loads(busy.stdout)["status"] == "busy"
        finally:
            publisher.kill()
            publisher.wait(timeout=10)
    cleaned = _cli(tmp_path, "--apply")
    assert cleaned.returncode == 0
    assert json.loads(cleaned.stdout) == {
        "status": "ok", "eligible": 0, "preserved": 1, "removed": 1, "failed": 0,
    }
    (remaining,) = (path for path in (tmp_path / ".qa-reports").iterdir() if path.is_dir())
    assert {path.name for path in remaining.iterdir()} == {
        "owner.json", "report.json", "failure-evidence.json", ".publication.json.tmp",
    }


def test_concurrent_cleanup_blocks_publishers_and_other_cleanup_processes(tmp_path, monkeypatch):
    run = publish(tmp_path, monkeypatch, with_evidence=True)
    script = PAUSE_CHILD + """
import json
from dataclasses import asdict
from datetime import UTC, datetime
from exercises.diagnostics import report_retention

remove = report_retention._remove_run
def hold_lock(directory, evidence, lock):
    pause()
    remove(directory, evidence, lock)

report_retention._remove_run = hold_lock
print(json.dumps(asdict(report_retention.cleanup_reports(Path.cwd(), apply=True,
                                                       now=datetime(2026, 12, 9, tzinfo=UTC)))))
"""
    with subprocess.Popen([sys._base_executable, "-B", "-c", script], cwd=tmp_path, env=_child_env(),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as cleaner:
        try:
            _wait_ready(cleaner, tmp_path)
            busy = _cli(tmp_path, "--dry-run")
            assert busy.returncode == 1 and json.loads(busy.stdout)["status"] == "busy"
            with pytest.raises(ReportStorageError):
                RunReportStorage.allocate(tmp_path, new_identity())
            assert run.is_dir()
            (tmp_path / "release").touch()
            output, _ = cleaner.communicate(timeout=15)
            assert cleaner.returncode == 0 and json.loads(output)["removed"] == 1
        finally:
            if cleaner.poll() is None:
                cleaner.kill()
                cleaner.wait(timeout=10)
    assert not run.exists()
