"""Scripted Flask dependency for isolated HTTP integration tests."""

import json
import re
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Event, Lock, Thread
from typing import Any

from flask import Flask, Response, jsonify, request
from werkzeug.datastructures import MultiDict
from werkzeug.serving import WSGIRequestHandler, make_server

from exercises.structured_data.json_strict_parsing import parse_json_strict


_OMITTED = object()
_HTTP_TOKEN = re.compile(r"[!#$%&'*+\-.^_`|~0-9A-Za-z]+")
type HeaderPairs = tuple[tuple[str, str], ...]
type QuerySnapshot = tuple[tuple[str, tuple[str, ...]], ...]


def _snapshot_headers(headers: Mapping[str, str] | None) -> HeaderPairs:
    if headers is None:
        return ()
    if not isinstance(headers, Mapping):
        raise ValueError("Headers must be a mapping")

    normalized = {}
    for name, value in headers.items():
        if not isinstance(name, str) or not _HTTP_TOKEN.fullmatch(name):
            raise ValueError("Invalid HTTP header name")
        if not isinstance(value, str) or any(
            (ord(char) < 32 and char != "\t") or ord(char) == 127 or ord(char) > 255
            for char in value
        ):
            raise ValueError("Invalid HTTP header value")
        lower_name = name.lower()
        if lower_name in normalized:
            raise ValueError("Duplicate header names are ambiguous")
        normalized[lower_name] = value
    return tuple(normalized.items())


def _group_query(query: MultiDict[str, str]) -> QuerySnapshot:
    return tuple(sorted((name, tuple(values)) for name, values in query.lists()))


def _snapshot_query(query: Iterable[tuple[str, str]]) -> QuerySnapshot:
    pairs = []
    for pair in query:
        if (
            not isinstance(pair, (list, tuple)) or len(pair) != 2
            or any(not isinstance(value, str) for value in pair)
        ):
            raise ValueError("Query must contain string key-value pairs")
        pairs.append((pair[0], pair[1]))
    return _group_query(MultiDict(pairs))


def _encode_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _snapshot_json(value: Any) -> str:
    try:
        encoded = _encode_json(value)
        # Check that serialization did not silently coerce non-JSON object keys.
        if parse_json_strict(encoded) != value:
            raise ValueError("JSON values must use string keys and JSON data types")
    except (TypeError, ValueError, RecursionError):
        raise ValueError("Body must be a finite, JSON-compatible value") from None
    return encoded


@dataclass(frozen=True, slots=True, init=False)
class ScriptedResponse:
    status: int
    headers: HeaderPairs = field(repr=False)
    body: bytes = field(repr=False)

    def __init__(
        self,
        status: int = 200,
        *,
        headers: Mapping[str, str] | None = None,
        json_body: Any = _OMITTED,
        raw_text: str | None = None,
    ) -> None:
        if type(status) is not int or not 200 <= status <= 599:
            raise ValueError("Response status must be a final HTTP status from 200 to 599")
        if raw_text is not None and not isinstance(raw_text, str):
            raise ValueError("Raw response text must be a string")
        if json_body is not _OMITTED and raw_text is not None:
            raise ValueError("Specify either a JSON body or raw text")

        response_headers = dict(_snapshot_headers(headers))
        if json_body is not _OMITTED:
            body = _snapshot_json(json_body).encode("utf-8")
            response_headers.setdefault("content-type", "application/json")
        elif raw_text is not None:
            body = raw_text.encode("utf-8")
            response_headers.setdefault("content-type", "text/plain; charset=utf-8")
        else:
            body = b""
        if status in {204, 205, 304} and body:
            raise ValueError(f"HTTP {status} responses cannot contain a body")

        object.__setattr__(self, "status", status)
        object.__setattr__(self, "headers", tuple(response_headers.items()))
        object.__setattr__(self, "body", body)

    def _make_response(self) -> Response:
        return Response(self.body, status=self.status, headers=self.headers)


@dataclass(frozen=True, slots=True, init=False)
class Interaction:
    method: str
    path: str = field(repr=False)
    response: ScriptedResponse
    query: QuerySnapshot = field(repr=False)
    headers: HeaderPairs = field(repr=False)
    expected_json: str | None = field(repr=False)

    def __init__(
        self,
        method: str,
        path: str,
        response: ScriptedResponse,
        *,
        query: Iterable[tuple[str, str]] = (),
        headers: Mapping[str, str] | None = None,
        json_body: Any = _OMITTED,
    ) -> None:
        if not isinstance(method, str) or not _HTTP_TOKEN.fullmatch(method):
            raise ValueError("Invalid HTTP method")
        if (
            not isinstance(path, str) or not path.startswith("/") or path.startswith("//")
            or "?" in path or "#" in path or any(ord(char) < 32 for char in path)
        ):
            raise ValueError("Expected an absolute request path without an origin, query or fragment")
        if not isinstance(response, ScriptedResponse):
            raise ValueError("Interaction response must be a ScriptedResponse")

        object.__setattr__(self, "method", method.upper())
        object.__setattr__(self, "path", path)
        object.__setattr__(self, "response", response)
        object.__setattr__(self, "query", _snapshot_query(query))
        object.__setattr__(self, "headers", _snapshot_headers(headers))
        object.__setattr__(self, "expected_json", None if json_body is _OMITTED else _snapshot_json(json_body))


@dataclass(frozen=True, slots=True)
class RecordedRequest:
    method: str = field(repr=False)
    path: str = field(repr=False)
    query: QuerySnapshot = field(repr=False)
    present_selected_headers: tuple[str, ...] = field(repr=False)
    _encoded_json: str | None = field(repr=False)
    mismatches: tuple[str, ...]

    @property
    def has_json(self) -> bool:
        return self._encoded_json is not None

    @property
    def json_body(self) -> Any:
        """Return a fresh JSON value when the request contained valid JSON."""
        return json.loads(self._encoded_json) if self._encoded_json is not None else None


class InteractionVerificationError(AssertionError):
    """Raised when an expected interaction is missing or a request was unexpected."""


class _QuietRequestHandler(WSGIRequestHandler):
    def setup(self) -> None:
        super().setup()
        self.connection.settimeout(2)

    def log(self, type: str, message: str, *args: Any) -> None:
        # Werkzeug's access log includes request targets, which may carry sensitive values.
        pass


class VirtualService:
    """Consume scripted interactions in order and retain immutable request history."""

    def __init__(self, interactions: Iterable[Interaction]) -> None:
        self._interactions = tuple(interactions)
        if any(not isinstance(interaction, Interaction) for interaction in self._interactions):
            raise ValueError("Virtual service requires Interaction definitions")
        self._next = 0
        self._history: list[RecordedRequest] = []
        self._lock = Lock()
        self.app = Flask(__name__, static_folder=None)
        self.app.before_request(self._handle_request)

    @property
    def history(self) -> tuple[RecordedRequest, ...]:
        with self._lock:
            return tuple(self._history)

    def verify(self) -> None:
        with self._lock:
            remaining = len(self._interactions) - self._next
            unexpected = [
                f"request {index}: {', '.join(record.mismatches)}"
                for index, record in enumerate(self._history, start=1) if record.mismatches
            ]
        if remaining or unexpected:
            raise InteractionVerificationError(
                f"Unconsumed interactions: {remaining}. Unexpected requests: {len(unexpected)}. "
                + "; ".join(unexpected)
            )

    def _handle_request(self) -> Response:
        query = _group_query(request.args)
        encoded_json = None
        if request.is_json:
            try:
                encoded_json = _encode_json(parse_json_strict(request.get_data().decode("utf-8")))
            except (ValueError, RecursionError):
                pass

        with self._lock:
            if self._next == len(self._interactions):
                differences = ("sequence exhausted",)
                selected_headers = ()
                response = None
            else:
                expected = self._interactions[self._next]
                differences = self._mismatches(expected, query, encoded_json)
                selected_headers = tuple(name for name, _ in expected.headers if name in request.headers)
                response = None if differences else expected.response
                if response is not None:
                    self._next += 1

            self._history.append(RecordedRequest(
                request.method, request.path, query, selected_headers, encoded_json, differences,
            ))

        if response is not None:
            return response._make_response()
        result = jsonify({"error": {"code": "unexpected_request", "message": "Unexpected virtual service request."}})
        result.status_code = 409
        return result

    @staticmethod
    def _mismatches(expected: Interaction, query: QuerySnapshot, encoded_json: str | None) -> tuple[str, ...]:
        differences = []
        if request.method != expected.method:
            differences.append("method")
        if request.path != expected.path:
            differences.append("path")
        if query != expected.query:
            differences.append("query")
        if any(request.headers.get(name) != value for name, value in expected.headers):
            differences.append("selected headers")
        if expected.expected_json is not None and encoded_json != expected.expected_json:
            differences.append("JSON body")
        return tuple(differences)

    @contextmanager
    def serve(self) -> Iterator[str]:
        """Run this instance on an allocated loopback port for a test's lifetime."""
        stop = Event()
        with make_server("127.0.0.1", 0, self.app, request_handler=_QuietRequestHandler) as server:
            server.timeout = 0.1

            def serve_requests() -> None:
                while not stop.is_set():
                    server.handle_request()

            thread = Thread(target=serve_requests, daemon=True, name="virtual-service")
            thread.start()
            try:
                yield f"http://127.0.0.1:{server.server_port}"
            finally:
                stop.set()
                thread.join(timeout=5)
                if thread.is_alive():
                    raise RuntimeError("Virtual service thread did not terminate")
