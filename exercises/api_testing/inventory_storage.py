"""Inventory storage for validated API payloads."""

import json
from os import PathLike
from pathlib import Path
from threading import Lock
from typing import cast

from exercises.database_testing.database_client import DatabaseClient


_IDEMPOTENCY_CAPACITY = 1024
_MAX_SQLITE_INTEGER = (1 << 63) - 1


class IdempotencyConflict(Exception):
    """The key already belongs to a different request payload."""


class IdempotencyCapacityExceeded(Exception):
    """No new keyed requests can be recorded."""


def _replay(original: dict[str, object], payload: dict[str, object]) -> dict[str, object]:
    if any(original[field] != value for field, value in payload.items()):
        raise IdempotencyConflict
    return original


class MemoryInventoryStorage:
    """Keep a private inventory for one Flask application instance."""

    def __init__(self) -> None:
        self._items: dict[int, dict[str, object]] = {}
        self._idempotency_records: dict[str, dict[str, object]] = {}
        self._next_id = 1
        self._lock = Lock()

    def snapshot(self) -> list[dict[str, object]]:
        with self._lock:
            return [self._items[item_id].copy() for item_id in sorted(self._items)]

    def get(self, item_id: int) -> dict[str, object] | None:
        with self._lock:
            item = self._items.get(item_id)
            return None if item is None else item.copy()

    def create(self, payload: dict[str, object], key: str | None) -> dict[str, object]:
        with self._lock:
            if key is not None:
                original = self._idempotency_records.get(key)
                if original is not None:
                    return _replay(original, payload).copy()
                if len(self._idempotency_records) >= _IDEMPOTENCY_CAPACITY:
                    raise IdempotencyCapacityExceeded

            item = {"id": self._next_id, **payload}
            self._items[self._next_id] = item
            self._next_id += 1
            if key is not None:
                self._idempotency_records[key] = item
            return item.copy()

    def update(self, item_id: int, payload: dict[str, object]) -> dict[str, object] | None:
        with self._lock:
            current = self._items.get(item_id)
            if current is None:
                return None
            item = {**current, **payload}
            self._items[item_id] = item
            return item.copy()

    def delete(self, item_id: int) -> bool:
        with self._lock:
            return self._items.pop(item_id, None) is not None


def _encode_text(value: str) -> str | bytes:
    # SQLite TEXT bindings require valid UTF-8. JSON also accepts lone surrogates.
    if any("\ud800" <= character <= "\udfff" for character in value):
        return value.encode("utf-8", errors="surrogatepass")
    return value


def _decode_text(value: str | bytes) -> str:
    return value.decode("utf-8", errors="surrogatepass") if isinstance(value, bytes) else value


def _item_values(item: dict[str, object]) -> tuple[str | bytes, int | str, str | bytes]:
    quantity = cast(int, item["quantity"])
    # Keep larger Python integers exact instead of rounding them through SQLite REAL.
    return (
        _encode_text(cast(str, item["name"])),
        quantity if quantity <= _MAX_SQLITE_INTEGER else str(quantity),
        _encode_text(cast(str, item["status"])),
    )


def _item_from_row(row: tuple[object, ...]) -> dict[str, object]:
    item_id, name, quantity, status = row
    return {
        "id": item_id,
        "name": _decode_text(cast(str | bytes, name)),
        "quantity": int(cast(int | str, quantity)),
        "status": _decode_text(cast(str | bytes, status)),
    }


class SQLiteInventoryStorage:
    """Persist one inventory in a local file, owning a new client per operation."""

    def __init__(self, database_path: str | PathLike[str]) -> None:
        if Path(database_path) == Path(":memory:"):
            raise ValueError("SQLite inventory storage requires a file path")
        self._path = Path(database_path).absolute()
        with DatabaseClient(self._path, create_if_missing=True) as client:
            with client.transaction(immediate=True):
                client.execute("""
                    CREATE TABLE IF NOT EXISTS inventory (
                        id INTEGER PRIMARY KEY AUTOINCREMENT CHECK (id > 0),
                        name ANY NOT NULL CHECK (
                            typeof(name) IN ('text', 'blob')
                            AND length(CAST(name AS BLOB)) > 0
                        ),
                        quantity ANY NOT NULL CHECK (
                            (typeof(quantity) = 'integer' AND quantity >= 0)
                            OR (typeof(quantity) = 'text'
                                AND quantity NOT GLOB '*[^0-9]*'
                                AND (length(quantity) > 19
                                    OR (length(quantity) = 19
                                        AND quantity > '9223372036854775807'))
                                AND substr(quantity, 1, 1) <> '0')
                        ),
                        status ANY NOT NULL CHECK (
                            typeof(status) IN ('text', 'blob')
                            AND length(CAST(status AS BLOB)) > 0
                        )
                    ) STRICT
                """)
                # The original POST response survives updates and deletions.
                client.execute("""
                    CREATE TABLE IF NOT EXISTS inventory_idempotency (
                        request_key TEXT PRIMARY KEY,
                        original_response TEXT NOT NULL
                    ) STRICT
                """)

    def snapshot(self) -> list[dict[str, object]]:
        with DatabaseClient(self._path) as client:
            result = client.query("SELECT id, name, quantity, status FROM inventory ORDER BY id")
            return [_item_from_row(row) for row in result.rows]

    @staticmethod
    def _get_item(client: DatabaseClient, item_id: int) -> dict[str, object] | None:
        result = client.query(
            "SELECT id, name, quantity, status FROM inventory WHERE id = ?", (item_id,)
        )
        return _item_from_row(result.rows[0]) if result.rows else None

    def get(self, item_id: int) -> dict[str, object] | None:
        if item_id > _MAX_SQLITE_INTEGER:
            return None
        with DatabaseClient(self._path) as client:
            return self._get_item(client, item_id)

    def create(self, payload: dict[str, object], key: str | None) -> dict[str, object]:
        with DatabaseClient(self._path) as client:
            with client.transaction(immediate=True):
                if key is not None:
                    result = client.query(
                        "SELECT original_response FROM inventory_idempotency WHERE request_key = ?",
                        (key,),
                    )
                    if result.rows:
                        original = json.loads(result.rows[0][0])
                        return _replay(original, payload)
                    count = client.query("SELECT COUNT(*) FROM inventory_idempotency").rows[0][0]
                    if cast(int, count) >= _IDEMPOTENCY_CAPACITY:
                        raise IdempotencyCapacityExceeded

                inserted = client.execute(
                    "INSERT INTO inventory (name, quantity, status) VALUES (?, ?, ?)",
                    _item_values(payload),
                )
                item_id = inserted.last_insert_id
                if item_id is None:
                    raise RuntimeError("Inventory insert did not allocate an identifier")
                item = {"id": item_id, **payload}
                if key is not None:
                    client.execute(
                        "INSERT INTO inventory_idempotency (request_key, original_response) VALUES (?, ?)",
                        (key, json.dumps(item)),
                    )
                return item

    def update(self, item_id: int, payload: dict[str, object]) -> dict[str, object] | None:
        if item_id > _MAX_SQLITE_INTEGER:
            return None
        with DatabaseClient(self._path) as client:
            with client.transaction(immediate=True):
                current = self._get_item(client, item_id)
                if current is None:
                    return None
                item = {**current, **payload}
                client.execute(
                    "UPDATE inventory SET name = ?, quantity = ?, status = ? WHERE id = ?",
                    (*_item_values(item), item_id),
                )
                return item

    def delete(self, item_id: int) -> bool:
        if item_id > _MAX_SQLITE_INTEGER:
            return False
        with DatabaseClient(self._path) as client:
            with client.transaction(immediate=True):
                result = client.execute("DELETE FROM inventory WHERE id = ?", (item_id,))
                return result.affected_rows == 1
