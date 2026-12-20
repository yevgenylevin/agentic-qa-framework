"""Controller-only pytest adapter for diagnostic reports and opt-in storage."""

from contextlib import contextmanager
from enum import Enum
from uuid import UUID

import pytest

from exercises.diagnostics.context import RUN_ID_COLLISION_EXIT_CODE, RUN_ID_OPTION, new_identity
from exercises.diagnostics.events import Phase
from exercises.diagnostics.phase_events import PhaseOutcome
from exercises.diagnostics.report_aggregation import ReportCollector
from exercises.diagnostics.report_storage import ReportRunCollision, RunReportStorage
from exercises.diagnostics.reporting import ReportIssue, SafeRunReport, SessionStatus


REPORT_WORKER_FIELD = "qa_reporting_worker_id"
_FINAL_REPORT = pytest.StashKey[SafeRunReport]()


class ReportPublication(str, Enum):
    ALLOCATED = "allocated"
    ALLOCATION_FAILED = "allocation_failed"
    PUBLICATION_FAILED = "publication_failed"
    PUBLISHED = "published"


_PUBLICATION = pytest.StashKey[ReportPublication]()


def get_safe_run_report(config: pytest.Config) -> SafeRunReport | None:
    """Return the report after controller session finalization, if enabled."""
    return config.stash.get(_FINAL_REPORT, None)


def get_report_publication(config: pytest.Config) -> ReportPublication | None:
    """Return the controller's storage status separately from report completeness."""
    return config.stash.get(_PUBLICATION, None)


class PytestReportController:
    def __init__(self, config: pytest.Config, run_id: UUID, local_worker_id: UUID):
        self.config = config
        self.collector = ReportCollector(run_id)
        self._local_worker_id = local_worker_id
        self._workers: dict[object, UUID] = {}
        self._collected_workers: set[object] = set()
        self._finished_workers: set[object] = set()
        self._roster: tuple[str, ...] | None = None
        self._indices: dict[str, int] = {}
        self._started: set[int] = set()
        self._finished: set[int] = set()
        self._trusted_coverage = True
        self._interrupted = False
        self._storage: RunReportStorage | None = None

    @pytest.hookimpl(tryfirst=True)
    def pytest_sessionstart(self, session: pytest.Session) -> None:
        if not self.config.getoption("--qa-persist-report"):
            return
        try:
            self._storage = RunReportStorage.allocate(self.config.rootpath, self.collector.run_id)
        except ReportRunCollision:
            if self.config.getoption(RUN_ID_OPTION, default=None) is not None:
                pytest.exit("QA report run identity already exists.", returncode=RUN_ID_COLLISION_EXIT_CODE)
            self.config.stash[_PUBLICATION] = ReportPublication.ALLOCATION_FAILED
        except Exception:
            self.config.stash[_PUBLICATION] = ReportPublication.ALLOCATION_FAILED
        else:
            self.config.add_cleanup(self._storage.close)
            self.config.stash[_PUBLICATION] = ReportPublication.ALLOCATED

    def _publish_report(self) -> None:
        if self._storage is not None:
            try:
                self._storage.publish(
                    self.config.stash[_FINAL_REPORT],
                    failure_evidence=self.config.getoption("--qa-failure-evidence"),
                )
            except Exception:
                self.config.stash[_PUBLICATION] = ReportPublication.PUBLICATION_FAILED
            else:
                self.config.stash[_PUBLICATION] = ReportPublication.PUBLISHED
        status = get_report_publication(self.config)
        terminal = self.config.pluginmanager.get_plugin("terminalreporter")
        if status is not None and terminal is not None:
            try:
                terminal.write_line(f"QA report storage {status.value}")
            except OSError:
                pass

    @contextmanager
    def _guard(self):
        try:
            yield
        except Exception:
            self._trusted_coverage = False
            self.collector.issues.add(ReportIssue.COLLECTOR_ERROR)

    def _record_roster(self, ids: tuple[str, ...]) -> bool:
        if self._roster is None:
            self._roster = ids
            self._indices = {nodeid: index for index, nodeid in enumerate(ids)}
            if len(ids) != len(self._indices):
                self._indices.clear()
        valid = self._roster == ids and len(ids) == len(self._indices)
        self._trusted_coverage &= valid
        return valid

    @pytest.hookimpl(trylast=True)
    def pytest_collection_finish(self, session: pytest.Session) -> None:
        with self._guard():
            self._record_roster(tuple(item.nodeid for item in session.items))

    @pytest.hookimpl(optionalhook=True)
    def pytest_configure_node(self, node) -> None:
        with self._guard():
            worker_id = new_identity()
            self._workers[node] = worker_id
            node.workerinput[REPORT_WORKER_FIELD] = worker_id.hex

    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(self, node, ids) -> None:
        with self._guard():
            if self._record_roster(tuple(ids)) and node in self._workers:
                self._collected_workers.add(node)

    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(self, node, error) -> None:
        with self._guard():
            if error is not None:
                self.collector.issues.add(ReportIssue.WORKER_LOST)
                self._trusted_coverage = False
            else:
                self._finished_workers.add(node)
                status = node.workeroutput.get("exitstatus")
                if status == pytest.ExitCode.INTERRUPTED:
                    self._interrupted = True
                elif status not in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED, pytest.ExitCode.NO_TESTS_COLLECTED):
                    self.collector.issues.add(ReportIssue.SESSION_ERROR)

    def _lifecycle(self, nodeid: str, observed: set[int]) -> None:
        index = self._indices.get(nodeid)
        if index is None or index in observed:
            self._trusted_coverage = False
        else:
            observed.add(index)

    def pytest_runtest_logstart(self, nodeid: str) -> None:
        with self._guard():
            self._lifecycle(nodeid, self._started)

    def pytest_runtest_logfinish(self, nodeid: str) -> None:
        with self._guard():
            self._lifecycle(nodeid, self._finished)

    @pytest.hookimpl(trylast=True)
    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        with self._guard():
            observed = False
            try:
                try:
                    phase, outcome = Phase(report.when), PhaseOutcome(report.outcome)
                except ValueError:
                    # xdist emits a synthetic, non-phase report when a running worker dies.
                    self._trusted_coverage = False
                    return
                index = self._indices.get(report.nodeid)
                if self._workers:
                    node = getattr(report, "node", None)
                    worker_id = self._workers.get(node)
                    item_index = getattr(report, "item_index", None)
                    if node not in self._collected_workers or type(item_index) is not int or item_index != index:
                        worker_id = None
                else:
                    worker_id = self._local_worker_id
                if index is None or worker_id is None or index not in self._started or index in self._finished:
                    self._trusted_coverage = False
                    self.collector.issues.add(ReportIssue.INVALID_PROJECTION)
                    return
                self.collector.observe(index, worker_id, phase, outcome, getattr(report, "qa_diagnostic_event", None))
                observed = True
            finally:
                if not observed and report.failed:
                    self.collector.record_unattributed_native_failure()

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed:
            self.collector.issues.add(ReportIssue.COLLECTION_FAILED)

    def pytest_internalerror(self) -> None:
        self.collector.issues.add(ReportIssue.SESSION_ERROR)

    def pytest_keyboard_interrupt(self, excinfo: pytest.ExceptionInfo) -> None:
        if not (excinfo.type is pytest.Session.Interrupted and ReportIssue.COLLECTION_FAILED in self.collector.issues):
            self._interrupted = True

    def _coverage(self, session: pytest.Session) -> bool:
        if (
            not self._trusted_coverage or self._roster is None or session.testscollected != len(self._roster)
            or any(self.config.getoption(option, default=False) for option in ("collectonly", "setuponly", "setupplan"))
        ):
            return False
        if self._workers and (
            self.config.getoption("dist", default="no") != "load"
            or self._workers.keys() != self._collected_workers
            or self._workers.keys() != self._finished_workers
        ):
            return False
        expected = set(range(len(self._roster)))
        return self._started == self._finished == expected and self.collector.native_coverage(expected)

    @pytest.hookimpl(wrapper=True, tryfirst=True)
    def pytest_sessionfinish(self, session: pytest.Session):
        try:
            return (yield)
        except BaseException:
            self.collector.issues.add(ReportIssue.SESSION_ERROR)
            raise
        finally:
            interrupted = self._interrupted or (
                session.exitstatus == pytest.ExitCode.INTERRUPTED
                and ReportIssue.COLLECTION_FAILED not in self.collector.issues
            )
            status = SessionStatus.INTERRUPTED if interrupted else SessionStatus.FINISHED
            if session.exitstatus not in (
                pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED,
                pytest.ExitCode.NO_TESTS_COLLECTED, pytest.ExitCode.INTERRUPTED,
            ) or (
                session.exitstatus == pytest.ExitCode.TESTS_FAILED and not self.collector.native_failure
                and ReportIssue.COLLECTION_FAILED not in self.collector.issues
            ):
                self.collector.issues.add(ReportIssue.SESSION_ERROR)
            try:
                coverage = False
                with self._guard():
                    coverage = status is SessionStatus.FINISHED and self._coverage(session)
                self.config.stash[_FINAL_REPORT] = self.collector.finish(status, coverage)
            except Exception:
                issues = self.collector.issues | {ReportIssue.COLLECTOR_ERROR}
                if self.collector.native_failure:
                    issues.add(ReportIssue.TEST_FAILURE_WITHOUT_EVIDENCE)
                self.config.stash[_FINAL_REPORT] = SafeRunReport(
                    self.collector.run_id, session_status=status, issues=tuple(issues),
                )
            finally:
                self._roster = None
                self._indices.clear()
                self._workers.clear()
                self._collected_workers.clear()
                self._finished_workers.clear()
            self._publish_report()
