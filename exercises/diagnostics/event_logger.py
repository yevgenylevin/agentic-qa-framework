"""Emit validated diagnostic events through standard logging."""

import json
import logging

from exercises.diagnostics.events import DiagnosticEvent


LOGGER_NAME = "qa.diagnostics"

_logger = logging.getLogger(LOGGER_NAME)


def emit_event(event: DiagnosticEvent) -> None:
    if type(event) is not DiagnosticEvent:
        raise TypeError("Expected a DiagnosticEvent")

    payload = event.to_dict()

    _logger.log(
        event.level,
        json.dumps(payload, sort_keys=True),
        extra={"qa_event": payload},
    )
