import json
import os
import secrets
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pytest

from exercises.diagnostics.context import DiagnosticContext, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.failures import summarize_failure
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics import report_storage
from exercises.diagnostics.report_storage import ReportStorageError, RunReportStorage
from exercises.diagnostics.reporting import ExecutionEvidence, SafeRunReport


def test_exclusive_run_allocation_and_publication(tmp_path):
    run_id = new_identity()
    report = SafeRunReport(run_id)
    run = tmp_path / ".qa-reports" / run_id.hex
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        assert json.loads((run / "owner.json").read_text(encoding="utf-8")) == {
            "storage_version": 1, "run_id": run_id.hex,
        }
        assert not (run / "report.json").exists()
        with pytest.raises(ReportStorageError):
            RunReportStorage.allocate(tmp_path, run_id)
        storage.publish(report)
        with pytest.raises(ReportStorageError):
            storage.publish(report)
    expected = json.dumps(report.to_dict(), sort_keys=True, separators=(",", ":")) + "\n"
    assert (run / "report.json").read_bytes() == expected.encode("utf-8")
    assert {path.name for path in run.iterdir()} == {"owner.json", "report.json", "publication.json"}


def test_concurrent_invocations_share_only_the_root(tmp_path):
    ids = [new_identity() for _ in range(3)]

    def publish(run_id):
        with RunReportStorage.allocate(tmp_path, run_id) as storage:
            storage.publish(SafeRunReport(run_id))

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(publish, ids))
    for run_id in ids:
        report = tmp_path / ".qa-reports" / run_id.hex / "report.json"
        assert json.loads(report.read_text(encoding="utf-8"))["run_id"] == run_id.hex


def test_concurrent_claims_for_the_same_run_have_one_winner(tmp_path):
    run_id = new_identity()

    def allocate_and_publish(_):
        try:
            with RunReportStorage.allocate(tmp_path, run_id) as storage:
                storage.publish(SafeRunReport(run_id))
        except ReportStorageError:
            return False
        return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(allocate_and_publish, range(2))) == [False, True]
    assert (tmp_path / ".qa-reports" / run_id.hex / "report.json").is_file()


def test_preserves_existing_unowned_root(tmp_path):
    root = tmp_path / ".qa-reports"
    root.mkdir(mode=0o700)
    marker = root / "user.txt"
    marker.write_text("keep", encoding="utf-8")
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path, new_identity())
    assert tuple(root.iterdir()) == (marker,)
    assert marker.read_text(encoding="utf-8") == "keep"


@pytest.mark.parametrize("run_id", ["../outside", "/absolute", r"C:\outside", r"..\outside"])
def test_rejects_path_like_run_ids_before_creating_storage(tmp_path, run_id):
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path, run_id)
    assert not (tmp_path / ".qa-reports").exists()


def test_rejects_checkout_parent_traversal(tmp_path):
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path / ".." / tmp_path.name, new_identity())
    assert not (tmp_path / ".qa-reports").exists()


@pytest.mark.parametrize("entry", ["file", "run_directory"])
def test_preserves_existing_entries(tmp_path, entry):
    root = tmp_path / ".qa-reports"
    run_id = new_identity()
    if entry == "file":
        marker = root
    else:
        with RunReportStorage.allocate(tmp_path, new_identity()):
            pass
        run = root / run_id.hex
        run.mkdir(mode=0o700)
        marker = run / "user.txt"
    marker.write_bytes(b"existing content")
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path, run_id)
    assert marker.read_bytes() == b"existing content"


@pytest.mark.parametrize("target", ["root", "checkout"])
def test_rejects_directory_symlink_when_supported(tmp_path, target):
    destination = tmp_path / "destination"
    destination.mkdir()
    link = tmp_path / (".qa-reports" if target == "root" else "checkout")
    try:
        link.symlink_to(destination, target_is_directory=True)
    except OSError:
        pytest.skip("Creating directory symlinks is unavailable")
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path if target == "root" else link, new_identity())
    assert list(destination.iterdir()) == []


@pytest.mark.skipif(os.name != "nt", reason="Windows junction test")
def test_rejects_windows_junction(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    junction = tmp_path / ".qa-reports"
    result = subprocess.run(
        ["cmd.exe", "/d", "/c", "mklink", "/J", str(junction), str(target)],
        capture_output=True, timeout=15,
    )
    if result.returncode:
        pytest.skip("Creating a junction is unavailable")
    try:
        assert junction.is_junction()
        with pytest.raises(ReportStorageError):
            RunReportStorage.allocate(tmp_path, new_identity())
        assert list(target.iterdir()) == []
    finally:
        junction.rmdir()


def test_existing_report_is_never_overwritten(tmp_path):
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        run = tmp_path / ".qa-reports" / run_id.hex
        final = run / "report.json"
        final.write_bytes(b"already present")
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id))
    assert final.read_bytes() == b"already present"
    assert {path.name for path in run.iterdir()} == {"owner.json", "report.json"}


@pytest.mark.parametrize("problem", [OSError, KeyboardInterrupt])
def test_publication_failure_leaves_incomplete_owned_directory(tmp_path, monkeypatch, problem):
    run_id = new_identity()
    run = tmp_path / ".qa-reports" / run_id.hex

    def fail_link(directory, staged, final):
        assert final == "report.json"
        assert json.loads((directory.path / staged).read_bytes())["run_id"] == run_id.hex
        assert not (directory.path / final).exists()
        raise problem("injected publication failure")

    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        monkeypatch.setattr(report_storage._Directory, "link", fail_link)
        error = ReportStorageError if problem is OSError else KeyboardInterrupt
        with pytest.raises(error):
            storage.publish(SafeRunReport(run_id))
    assert {path.name for path in run.iterdir()} == {"owner.json"}


def test_partial_staging_write_leaves_no_final_or_temporary_file(tmp_path, monkeypatch):
    run_id = new_identity()
    run = tmp_path / ".qa-reports" / run_id.hex
    original = os.fdopen

    class PartialFile:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            self.stream.__enter__()
            return self

        def __exit__(self, *args):
            self.stream.__exit__(*args)

        def fileno(self):
            return self.stream.fileno()

        def write(self, payload):
            self.stream.write(payload[:10])
            raise OSError("controlled partial write")

    def open_file(fd, mode):
        stream = original(fd, mode)
        return PartialFile(stream) if mode == "wb" else stream

    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        monkeypatch.setattr(report_storage.os, "fdopen", open_file)
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id))
    assert {path.name for path in run.iterdir()} == {"owner.json"}


@pytest.mark.parametrize("with_evidence", [False, True])
def test_sensitive_exception_is_absent_from_staged_and_final_bytes(tmp_path, monkeypatch, with_evidence):
    context = DiagnosticContext(new_identity(), new_identity(), new_identity())
    sentinel = secrets.token_hex(24)
    error = RuntimeError(sentinel)
    error.add_note(sentinel)
    event = PhaseEvent(Phase.CALL, PhaseOutcome.FAILED, 1, summarize_failure(error), context)
    report = SafeRunReport(context.run_id, (ExecutionEvidence(context, (event,)),))
    original = report_storage._Directory.link

    def check_staged(directory, staged, final):
        if sentinel in staged or sentinel.encode("ascii") in (directory.path / staged).read_bytes():
            pytest.fail("Sensitive data reached staged storage", pytrace=False)
        return original(directory, staged, final)

    monkeypatch.setattr(report_storage._Directory, "link", check_staged)
    with RunReportStorage.allocate(tmp_path, context.run_id) as storage:
        storage.publish(report, failure_evidence=with_evidence)
    root = tmp_path / ".qa-reports"
    for path in root.rglob("*"):
        if sentinel in path.name or (path.is_file() and sentinel.encode("ascii") in path.read_bytes()):
            pytest.fail("Sensitive data reached finalized storage", pytrace=False)


def test_rejects_preexisting_failure_attachment_without_overwrite(tmp_path):
    run_id = new_identity()
    run = tmp_path / ".qa-reports" / run_id.hex
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        existing = run / "failure-evidence.json"
        existing.write_bytes(b"preexisting")
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id), failure_evidence=True)
    assert existing.read_bytes() == b"preexisting"
    assert {item.name for item in run.iterdir()} == {"owner.json", "failure-evidence.json"}


@pytest.mark.parametrize("artifact", [{"arbitrary": "data"}, "failure.txt", b"raw", 1])
def test_rejects_arbitrary_attachment_arguments(tmp_path, artifact):
    run_id = new_identity()
    run = tmp_path / ".qa-reports" / run_id.hex
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id), failure_evidence=artifact)
    assert {item.name for item in run.iterdir()} == {"owner.json"}


def test_rejects_changed_ownership_record(tmp_path):
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        run = tmp_path / ".qa-reports" / run_id.hex
        (run / "owner.json").write_bytes(b"changed")
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id))
    assert not (run / "report.json").exists()


def test_run_path_substitution_is_blocked_or_detected(tmp_path):
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        root = tmp_path / ".qa-reports"
        run = root / run_id.hex
        moved = root / "moved"
        try:
            run.rename(moved)
        except PermissionError:
            if os.name != "nt":
                raise
            storage.publish(SafeRunReport(run_id))
            assert (run / "report.json").is_file()
        else:
            run.mkdir(mode=0o700)
            with pytest.raises(ReportStorageError):
                storage.publish(SafeRunReport(run_id))
            assert not (run / "report.json").exists()
            assert not (moved / "report.json").exists()


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory and file modes")
def test_posix_permissions_exclude_group_and_other(tmp_path):
    run_id = new_identity()
    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        storage.publish(SafeRunReport(run_id))
    root = tmp_path / ".qa-reports"
    run = root / run_id.hex
    assert all(path.stat().st_mode & 0o077 == 0 for path in (root, run, *run.iterdir()))
    root.chmod(0o755)
    with pytest.raises(ReportStorageError):
        RunReportStorage.allocate(tmp_path, new_identity())


@pytest.mark.skipif(os.name != "posix", reason="POSIX descriptor-relative publication")
def test_posix_relocation_during_link_does_not_report_success(tmp_path, monkeypatch):
    run_id = new_identity()
    root = tmp_path / ".qa-reports"
    run = root / run_id.hex
    moved = root / "moved"
    original = report_storage._Directory.link

    def relocate(directory, source, destination):
        run.rename(moved)
        run.mkdir(mode=0o700)
        original(directory, source, destination)

    with RunReportStorage.allocate(tmp_path, run_id) as storage:
        monkeypatch.setattr(report_storage._Directory, "link", relocate)
        with pytest.raises(ReportStorageError):
            storage.publish(SafeRunReport(run_id))
    assert list(run.iterdir()) == []
    assert json.loads((moved / "report.json").read_bytes())["run_id"] == run_id.hex
