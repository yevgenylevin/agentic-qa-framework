"""Opt-in safe pytest phase diagnostics."""

import math
from uuid import UUID

import pytest

from exercises.diagnostics.capture_policy import validate_capture_options, validate_native_debug
from exercises.diagnostics.context import (
    DiagnosticContext,
    RUN_ID_OPTION,
    new_identity,
    restore_identity,
)
from exercises.diagnostics.event_logger import emit_event
from exercises.diagnostics.events import MAX_DURATION_MS, Phase
from exercises.diagnostics.failures import (
    ErrorCategory,
    FailureSummary,
    summarize_failure,
)
from exercises.diagnostics.phase_events import PhaseEvent, PhaseOutcome
from exercises.diagnostics.pytest_reporting import REPORT_WORKER_FIELD, PytestReportController


RUN_KEY = pytest.StashKey[UUID]()
WORKER_KEY = pytest.StashKey[UUID]()
CONTEXT_KEY = pytest.StashKey[DiagnosticContext]()

WORKER_RUN_FIELD = "qa_diagnostic_run_id"


def pytest_addoption(parser: pytest.Parser, pluginmanager: pytest.PytestPluginManager) -> None:
    # When loaded by the root conftest, the historic hook runs during initial
    # conftest loading, after pytest's preliminary parse and before its writer.
    config = pluginmanager.get_plugin("pytestconfig")
    parsed_options = getattr(config, "known_args_namespace", None)
    validate_native_debug(getattr(parsed_options, "debug", None))

    group = parser.getgroup("qa diagnostics")

    group.addoption(
        "--qa-diagnostics",
        action="store_true",
        default=False,
        help="Enable restricted QA phase diagnostic events.",
    )
    group.addoption(
        "--qa-report",
        action="store_true",
        default=False,
        help="Aggregate a safe report in controller memory.",
    )
    group.addoption(
        "--qa-persist-report",
        action="store_true",
        default=False,
        help="Publish the controller's safe report locally. Requires --qa-report.",
    )
    group.addoption(
        "--qa-failure-evidence",
        action="store_true",
        default=False,
        help="Publish structured failure evidence. Requires --qa-report and --qa-persist-report.",
    )
    group.addoption(RUN_ID_OPTION, default=None, help="Internal application-owned report run ID.")


def _projects_phases(config: pytest.Config) -> bool:
    return config.getoption("--qa-diagnostics") or config.getoption("--qa-report")


@pytest.hookimpl(tryfirst=True)
def pytest_load_initial_conftests(early_config: pytest.Config) -> None:
    # This hook is available when the plugin is registered before conftest loading.
    validate_native_debug(getattr(early_config.known_args_namespace, "debug", None))


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config: pytest.Config) -> None:
    validate_capture_options(config)

    if config.getoption("--qa-failure-evidence") and not (
        config.getoption("--qa-report") and config.getoption("--qa-persist-report")
    ):
        raise pytest.UsageError("--qa-failure-evidence requires --qa-report and --qa-persist-report.")
    if config.getoption("--qa-persist-report") and not config.getoption("--qa-report"):
        raise pytest.UsageError("--qa-persist-report requires --qa-report.")

    supplied_id = config.getoption(RUN_ID_OPTION)
    expected_id = None
    if supplied_id is not None:
        if not config.getoption("--qa-persist-report"):
            raise pytest.UsageError("The internal QA run ID requires report persistence.")
        try:
            expected_id = restore_identity(supplied_id)
        except (TypeError, ValueError):
            raise pytest.UsageError("Invalid internal QA run ID.") from None

    if not _projects_phases(config):
        return

    reporting = config.getoption("--qa-report")
    is_worker = hasattr(config, "workerinput")
    try:
        if is_worker:
            run_id = restore_identity(
                config.workerinput[WORKER_RUN_FIELD]
            )
            if expected_id is not None and run_id != expected_id:
                raise ValueError("QA worker run identity mismatch.")
        else:
            run_id = expected_id if expected_id is not None else new_identity()

        worker_id = (
            restore_identity(config.workerinput[REPORT_WORKER_FIELD])
            if reporting and is_worker else new_identity()
        )

        config.stash[RUN_KEY] = run_id
        config.stash[WORKER_KEY] = worker_id

    except Exception:
        if expected_id is not None:
            raise pytest.UsageError("Invalid QA worker identity transport.") from None
        # Missing or invalid context disables event projection.
        # Workers must not invent replacement run identities.
        return

    if reporting and not is_worker:
        config.pluginmanager.register(PytestReportController(config, run_id, worker_id))


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    if not _projects_phases(node.config):
        return

    run_id = node.config.stash.get(RUN_KEY, None)

    if run_id is not None:
        node.workerinput[WORKER_RUN_FIELD] = run_id.hex


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item: pytest.Item, nextitem):
    if not _projects_phases(item.config):
        return (yield)

    try:
        try:
            item.stash[CONTEXT_KEY] = DiagnosticContext(
                run_id=item.config.stash[RUN_KEY],
                worker_id=item.config.stash[WORKER_KEY],
                test_id=new_identity(),
            )
        except Exception:
            pass

        return (yield)

    finally:
        if CONTEXT_KEY in item.stash:
            del item.stash[CONTEXT_KEY]


def _duration_ms(duration: float) -> int:
    if type(duration) not in (float, int):
        raise TypeError("Invalid report duration")

    if not math.isfinite(duration) or duration < 0:
        raise ValueError("Invalid report duration")

    if duration > MAX_DURATION_MS / 1000:
        raise ValueError("Report duration exceeds diagnostic limit")

    return int(duration * 1000)


def _failure_summary(call: pytest.CallInfo) -> FailureSummary:
    if call.excinfo is None:
        return FailureSummary(
            categories=(ErrorCategory.OTHER,),
            truncated=False,
            has_notes=False,
        )

    return summarize_failure(call.excinfo.value)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo,
):
    report = yield

    if not _projects_phases(item.config):
        return report

    try:
        context = item.stash[CONTEXT_KEY]
        phase = Phase(report.when)
        outcome = PhaseOutcome(report.outcome)

        event = PhaseEvent(
            phase=phase,
            outcome=outcome,
            duration_ms=_duration_ms(report.duration),
            failure=(
                _failure_summary(call)
                if outcome is PhaseOutcome.FAILED
                else None
            ),
            context=context,
        )

        report.qa_diagnostic_event = event.to_dict()

        if item.config.getoption("--qa-diagnostics"):
            emit_event(event)

    except Exception:
        # Preserve native test outcomes if diagnostics fail.
        pass

    return report
