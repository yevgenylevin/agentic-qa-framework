import re
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from operator import itemgetter
from threading import Lock
from types import MappingProxyType
from typing import cast

from flask import Flask, Response, jsonify, request
from werkzeug.exceptions import BadRequest, HTTPException

from exercises.api_testing.authorization_policy import (
    can_access_resources,
    can_delete_resource,
    can_read_resource,
)
from exercises.api_testing.server_authentication import (
    API_KEY_CHALLENGE,
    BASIC_CHALLENGE,
    BEARER_CHALLENGE,
    SyntheticIdentity,
    authenticate_api_key,
    authenticate_basic,
    authenticate_bearer,
    identity_payload,
    synthetic_identities,
)
from exercises.api_testing.token_manager import (
    Clock,
    TokenManager,
    TokenValidationError,
)


_ITEM_FIELDS = frozenset({"name", "quantity", "status"})
_ITEM_SORT_FIELDS = frozenset({"id", "name", "quantity", "status"})
_ITEM_PAGE_QUERY_FIELDS = frozenset({
    "page", "limit", "status", "name", "min_quantity", "max_quantity", "sort", "order",
})
_QUANTITY_FILTER_MAXIMUM = 1_000_000_000
_IDEMPOTENCY_KEY_PATTERN = re.compile(r"[A-Za-z0-9_.-]{1,128}")
_IDEMPOTENCY_CAPACITY = 1024
_UNAUTHORIZED_MESSAGE = (
    "Authentication required or invalid credentials."
)


@dataclass(frozen=True, slots=True)
class _ProtectedResource:
    id: int
    owner_id: int
    name: str


@dataclass(frozen=True, slots=True)
class _IdempotencyRecord:
    payload: Mapping[str, object]
    response: Mapping[str, object]
    location: str


class _CrudError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message


def _error_response(
    status_code: int,
    code: str,
    message: str,
) -> tuple[Response, int]:
    return jsonify({
        "error": {
            "code": code,
            "message": message,
        },
    }), status_code


def _authentication_error_response(
    challenge: str,
) -> tuple[Response, int]:
    response, status_code = _error_response(
        401,
        "unauthorized",
        _UNAUTHORIZED_MESSAGE,
    )
    response.headers["WWW-Authenticate"] = challenge
    return response, status_code


def _forbidden_response() -> tuple[Response, int]:
    return _error_response(403, "forbidden", "Insufficient permissions.")


def _protected_resource_not_found() -> tuple[Response, int]:
    return _error_response(404, "not_found", "Protected resource was not found.")


def _read_query_integer(name: str, *, minimum: int, maximum: int) -> int | None:
    values = request.args.getlist(name)
    if not values:
        return None

    if len(values) == 1 and values[0].isascii() and values[0].isdecimal():
        # Strip leading zeros and bound the significant digits before int conversion.
        digits = values[0].lstrip("0")
        if len(digits) <= len(str(maximum)):
            number = int(digits or "0")
            if minimum <= number <= maximum:
                return number

    raise _CrudError(
        400,
        "invalid_query",
        f"{name} must be a single integer from {minimum} to {maximum}.",
    )


def _read_query_text(name: str) -> str | None:
    values = request.args.getlist(name)
    if not values:
        return None
    if len(values) == 1 and values[0].strip():
        return values[0]
    raise _CrudError(400, "invalid_query", f"{name} must be a single non-blank value.")


def _read_json_object() -> dict[str, object]:
    if not request.is_json:
        raise _CrudError(
            415,
            "unsupported_media_type",
            "Request content must be JSON.",
        )

    try:
        payload = request.get_json()
    except BadRequest:
        raise _CrudError(
            400,
            "invalid_json",
            "Request body must contain valid JSON.",
        ) from None

    if not isinstance(payload, dict):
        raise _CrudError(
            400,
            "invalid_payload",
            "Request body must be a JSON object.",
        )

    return payload


def _validate_item_payload(
    payload: dict[str, object],
    *,
    require_all: bool,
) -> dict[str, object]:
    if "id" in payload:
        raise _CrudError(
            400,
            "invalid_payload",
            "The id field is managed by the server.",
        )

    unknown_fields = payload.keys() - _ITEM_FIELDS
    if unknown_fields:
        raise _CrudError(
            400,
            "invalid_payload",
            "Request contains unsupported fields.",
        )

    supplied_fields = payload.keys()
    if require_all and supplied_fields != _ITEM_FIELDS:
        raise _CrudError(
            400,
            "invalid_payload",
            "name, quantity, and status are required.",
        )

    if not require_all and not supplied_fields:
        raise _CrudError(
            400,
            "invalid_payload",
            "PATCH requires at least one mutable field.",
        )

    for field in ("name", "status"):
        if field in payload:
            value = payload[field]
            if not isinstance(value, str) or not value.strip():
                raise _CrudError(
                    400,
                    "invalid_payload",
                    f"{field} must be a non-blank string.",
                )

    if "quantity" in payload:
        quantity = payload["quantity"]
        if type(quantity) is not int or quantity < 0:
            raise _CrudError(
                400,
                "invalid_payload",
                "quantity must be a non-negative integer.",
            )

    return payload


def create_app(
    *,
    token_manager: TokenManager | None = None,
    signing_key: bytes | None = None,
    clock: Clock | None = None,
) -> Flask:
    if token_manager is not None and (
        signing_key is not None or clock is not None
    ):
        raise ValueError(
            "Inject either a token manager or its individual dependencies."
        )

    manager = token_manager
    if manager is None:
        manager = TokenManager(
            synthetic_identities(),
            signing_key=signing_key,
            clock=clock,
        )

    app = Flask(__name__)
    app.extensions["token_manager"] = manager
    items: dict[int, dict[str, object]] = {}
    idempotency_records: dict[str, _IdempotencyRecord] = {}
    next_item_id = 1
    items_lock = Lock()
    resources = {
        1: _ProtectedResource(1, 101, "Viewer resource"),
        2: _ProtectedResource(2, 303, "Second viewer resource"),
        3: _ProtectedResource(3, 202, "Administrator resource"),
    }
    resources_lock = Lock()

    @app.errorhandler(_CrudError)
    def handle_crud_error(error: _CrudError):
        return _error_response(
            error.status_code,
            error.code,
            error.message,
        )

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        if not (
            request.path == "/items"
            or request.path.startswith("/items/")
        ):
            return error

        if error.code == 404:
            return _error_response(
                404,
                "not_found",
                "Item resource was not found.",
            )

        if error.code == 405:
            response, _ = _error_response(
                405,
                "method_not_allowed",
                "Method is not allowed for this item resource.",
            )
            response.status_code = 405
            allow_header = error.get_response().headers.get("Allow")
            if allow_header is not None:
                response.headers["Allow"] = allow_header
            return response

        return error

    @app.get("/health")
    def health():
        return jsonify({
            "status": "healthy",
            "service": "qa-training-api"
        }), 200

    @app.get("/users/1")
    def get_user():
        return jsonify({
            "id": 1,
            "username": "qa_user",
            "active": True,
            "roles": ["tester", "viewer"]
        }), 200

    @app.get("/auth/basic/me")
    def get_basic_identity():
        identity = authenticate_basic(
            request.authorization,
            api_key_present="X-API-Key" in request.headers,
        )
        if identity is None:
            return _authentication_error_response(BASIC_CHALLENGE)
        return jsonify(identity_payload(identity)), 200

    @app.get("/auth/api-key/me")
    def get_api_key_identity():
        identity = authenticate_api_key(
            request.headers.get("X-API-Key"),
            authorization_header_present=(
                "Authorization" in request.headers
            ),
        )
        if identity is None:
            return _authentication_error_response(API_KEY_CHALLENGE)
        return jsonify(identity_payload(identity)), 200

    @app.get("/auth/bearer/me")
    def get_bearer_identity():
        identity = authenticate_bearer(
            request.authorization,
            api_key_present="X-API-Key" in request.headers,
        )
        if identity is None:
            return _authentication_error_response(BEARER_CHALLENGE)
        return jsonify(identity_payload(identity)), 200

    @app.post("/auth/token")
    def issue_access_token():
        identity = authenticate_basic(
            request.authorization,
            api_key_present="X-API-Key" in request.headers,
        )
        if identity is None:
            return _authentication_error_response(BASIC_CHALLENGE)

        issued_token = manager.issue_token(identity.id)
        response = jsonify({
            "access_token": issued_token.access_token.reveal(),
            "token_type": "Bearer",
            "expires_in": issued_token.expires_in,
        })
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
        return response, 200

    @app.get("/auth/jwt/me")
    def get_jwt_identity():
        identity = _authenticate_jwt(manager)
        if identity is None:
            return _authentication_error_response(BEARER_CHALLENGE)
        return jsonify(identity_payload(identity)), 200

    @app.get("/auth/resources/<int:resource_id>")
    def get_protected_resource(resource_id: int):
        identity = _authenticate_jwt(manager)
        if identity is None:
            return _authentication_error_response(BEARER_CHALLENGE)
        if not can_access_resources(identity):
            return _forbidden_response()

        with resources_lock:
            resource = resources.get(resource_id)

        if resource is None:
            return _protected_resource_not_found()
        if not can_read_resource(identity, resource.owner_id):
            return _forbidden_response()
        return jsonify(asdict(resource)), 200

    @app.delete("/auth/resources/<int:resource_id>")
    def delete_protected_resource(resource_id: int):
        identity = _authenticate_jwt(manager)
        if identity is None:
            return _authentication_error_response(BEARER_CHALLENGE)
        if not can_delete_resource(identity):
            return _forbidden_response()

        with resources_lock:
            resource = resources.pop(resource_id, None)

        if resource is None:
            return _protected_resource_not_found()
        return Response(status=204)

    @app.post("/auth/token/revoke")
    def revoke_access_token():
        token = _jwt_bearer_token()
        if token is None:
            return _authentication_error_response(BEARER_CHALLENGE)

        try:
            manager.revoke_token(token)
        except TokenValidationError:
            return _authentication_error_response(BEARER_CHALLENGE)
        return Response(status=204)

    @app.get("/headers")
    def get_headers():
        allowed_headers = (
            "Accept",
            "User-Agent",
            "X-Environment",
            "X-Request-ID",
        )
        received_headers = {}

        for name in allowed_headers:
            value = request.headers.get(name)

            if value is not None:
                received_headers[name] = value

        return jsonify(received_headers), 200

    @app.get("/invalid-json")
    def invalid_json():
        return Response(
            '{"id": 1, "username": }',
            status=200,
            mimetype="application/json"
        )

    @app.get("/plain-text")
    def plain_text():
        return Response(
            "Service is available",
            status=200,
            mimetype="text/plain"
        )

    @app.get("/empty")
    def empty_response():
        return "", 204

    @app.get("/mislabelled-json")
    def mislabelled_json():
        return Response(
            '{"status": "healthy"}',
            status=200,
            mimetype="text/plain"
        )

    @app.get("/problem")
    def problem():
        return Response(
            '{"title": "Bad Request", "status": 400}',
            status=400,
            mimetype="application/problem+json"
        )

    def snapshot_items() -> list[dict[str, object]]:
        with items_lock:
            return [
                items[item_id].copy()
                for item_id in sorted(items)
            ]

    @app.get("/items")
    def list_items():
        return jsonify(snapshot_items()), 200

    @app.get("/items/paginated")
    def list_paginated_items():
        if request.args.keys() - _ITEM_PAGE_QUERY_FIELDS:
            raise _CrudError(400, "invalid_query", "Query contains an unsupported parameter.")

        page = _read_query_integer("page", minimum=1, maximum=1_000_000) or 1
        limit = _read_query_integer("limit", minimum=1, maximum=100) or 10
        status = _read_query_text("status")
        name = _read_query_text("name")
        min_quantity = _read_query_integer(
            "min_quantity", minimum=0, maximum=_QUANTITY_FILTER_MAXIMUM
        )
        max_quantity = _read_query_integer(
            "max_quantity", minimum=0, maximum=_QUANTITY_FILTER_MAXIMUM
        )
        if min_quantity is not None and max_quantity is not None and min_quantity > max_quantity:
            raise _CrudError(400, "invalid_query", "min_quantity must not exceed max_quantity.")

        sort_field = _read_query_text("sort") or "id"
        order = _read_query_text("order") or "asc"
        if sort_field not in _ITEM_SORT_FIELDS:
            raise _CrudError(400, "invalid_query", "sort must be id, name, quantity or status.")
        if order not in {"asc", "desc"}:
            raise _CrudError(400, "invalid_query", "order must be asc or desc.")

        name_substring = name.casefold() if name is not None else None
        filtered_items = [
            item for item in snapshot_items()
            if (status is None or item["status"] == status)
            and (name_substring is None or name_substring in cast(str, item["name"]).casefold())
            and (min_quantity is None or cast(int, item["quantity"]) >= min_quantity)
            and (max_quantity is None or cast(int, item["quantity"]) <= max_quantity)
        ]
        # The snapshot is ID-ordered and stable sorting preserves ties in either direction.
        filtered_items.sort(key=itemgetter(sort_field), reverse=order == "desc")
        total = len(filtered_items)
        total_pages = (total + limit - 1) // limit
        offset = (page - 1) * limit

        return jsonify({
            "items": filtered_items[offset:offset + limit],
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1,
        }), 200

    @app.get("/items/<int:item_id>")
    def get_item(item_id: int):
        with items_lock:
            item = items.get(item_id)
            snapshot = None if item is None else item.copy()

        if snapshot is None:
            raise _CrudError(
                404,
                "not_found",
                "Item resource was not found.",
            )

        return jsonify(snapshot), 200

    @app.post("/items")
    def create_item():
        nonlocal next_item_id
        key = request.headers.get("Idempotency-Key")
        if key is not None and not _IDEMPOTENCY_KEY_PATTERN.fullmatch(key):
            raise _CrudError(400, "invalid_idempotency_key", "Idempotency-Key is invalid.")

        payload = _validate_item_payload(
            _read_json_object(),
            require_all=True,
        )

        snapshot: Mapping[str, object]
        with items_lock:
            existing = idempotency_records.get(key) if key is not None else None
            if existing is not None:
                if payload != existing.payload:
                    raise _CrudError(
                        409, "idempotency_conflict",
                        "Idempotency-Key was used with a different payload.",
                    )
                snapshot, location = existing.response, existing.location
            else:
                if key is not None and len(idempotency_records) >= _IDEMPOTENCY_CAPACITY:
                    raise _CrudError(
                        503, "idempotency_capacity_exceeded",
                        "Idempotency record capacity has been reached.",
                    )
                while next_item_id in items:
                    next_item_id += 1
                item_id = next_item_id
                next_item_id += 1
                item = {"id": item_id, **payload}
                items[item_id] = item
                snapshot = item.copy()
                location = f"/items/{item_id}"
                if key is not None:
                    idempotency_records[key] = _IdempotencyRecord(
                        MappingProxyType(payload.copy()), MappingProxyType(snapshot), location,
                    )

        return jsonify(dict(snapshot)), 201, {"Location": location}

    @app.put("/items/<int:item_id>")
    def replace_item(item_id: int):
        payload = _validate_item_payload(
            _read_json_object(),
            require_all=True,
        )

        with items_lock:
            if item_id not in items:
                raise _CrudError(
                    404,
                    "not_found",
                    "Item resource was not found.",
                )

            item = {"id": item_id, **payload}
            items[item_id] = item
            snapshot = item.copy()

        return jsonify(snapshot), 200

    @app.patch("/items/<int:item_id>")
    def update_item(item_id: int):
        payload = _validate_item_payload(
            _read_json_object(),
            require_all=False,
        )

        with items_lock:
            current_item = items.get(item_id)
            if current_item is None:
                raise _CrudError(
                    404,
                    "not_found",
                    "Item resource was not found.",
                )

            item = {**current_item, **payload}
            items[item_id] = item
            snapshot = item.copy()

        return jsonify(snapshot), 200

    @app.delete("/items/<int:item_id>")
    def delete_item(item_id: int):
        with items_lock:
            if item_id not in items:
                raise _CrudError(
                    404,
                    "not_found",
                    "Item resource was not found.",
                )
            del items[item_id]

        return "", 204

    return app


def _authenticate_jwt(manager: TokenManager) -> SyntheticIdentity | None:
    token = _jwt_bearer_token()
    if token is None:
        return None

    try:
        return manager.validate_token(token)
    except TokenValidationError:
        return None


def _jwt_bearer_token() -> str | None:
    raw_authorization = request.headers.get("Authorization", "")
    if "X-API-Key" in request.headers or "," in raw_authorization:
        return None

    authorization = request.authorization
    if (
        authorization is None
        or authorization.type.lower() != "bearer"
        or not isinstance(authorization.token, str)
    ):
        return None
    return authorization.token


app = create_app()
