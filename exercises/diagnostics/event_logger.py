"""Emit validated diagnostic events through standard logging."""

import json
import logging

from exercises.diagnostics.events import DiagnosticEvent
from exercises.diagnostics.phase_events import PhaseEvent


LOGGER_NAME = "qa.diagnostics"

_logger = logging.getLogger(LOGGER_NAME)


def emit_event(event: DiagnosticEvent | PhaseEvent) -> None:
    if type(event) not in (DiagnosticEvent, PhaseEvent):
        raise TypeError("Expected a validated diagnostic event")

    payload = event.to_dict()

    _logger.log(
        event.level,
        json.dumps(payload, sort_keys=True),
        extra={"qa_event": payload},
    )
