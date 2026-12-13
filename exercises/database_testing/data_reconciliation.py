"""Read-only reconciliation of SQLite inventory snapshots keyed by item code."""

import sqlite3
from collections import Counter
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass
from itertools import groupby
from operator import attrgetter
from typing import Literal, NamedTuple

type _Source = Literal["expected", "actual"]
type _Value = str | int | None | tuple[str | int | None, ...]

_VALID_STATUSES = ("active", "discontinued")
_COMPARISON_FIELDS = ("name", "quantity", "status", "category_id")
_READ_INVENTORY = """
    WITH inventory_rows AS (
        SELECT 'expected' AS source, item_code, name, quantity, status, category_id
        FROM main.expected_inventory
        UNION ALL
        SELECT 'actual', item_code, name, quantity, status, category_id
        FROM main.actual_inventory
    )
    SELECT r.source, r.item_code, r.name, r.quantity, r.status, r.category_id,
           r.category_id IS NOT NULL AND NOT EXISTS (
               SELECT 1 FROM main.categories AS c WHERE c.id = r.category_id
           ) AS invalid_category,
           r.status IS NULL OR r.status COLLATE BINARY NOT IN (?, ?) AS invalid_status
    FROM inventory_rows AS r
    ORDER BY r.item_code COLLATE BINARY
"""


@dataclass(frozen=True, slots=True)
class InventoryFinding:
    """One reconciliation discrepancy or rule violation.

    Source identifies the snapshot for rule violations. Their actual value is
    the tuple of distinct observed violations in that snapshot, and expected
    describes the rule. Record-presence and duplicate findings report counts.
    """

    category: str
    item_code: str | None
    field: str
    expected: _Value
    actual: _Value
    source: _Source | None = None


@dataclass(frozen=True, slots=True)
class InventoryReconciliation:
    findings: tuple[InventoryFinding, ...]
    expected_quantity_total: int | None
    actual_quantity_total: int | None

    @property
    def is_valid(self) -> bool:
        return not self.findings

    @property
    def finding_count(self) -> int:
        return len(self.findings)

    @property
    def finding_counts(self) -> dict[str, int]:
        return dict(Counter(finding.category for finding in self.findings))


class _InventoryRow(NamedTuple):
    source: _Source
    item_code: str
    name: str | None
    quantity: int | None
    status: str | None
    category_id: int | None
    invalid_category: bool
    invalid_status: bool


def _compare_item(
    item_code: str, expected: list[_InventoryRow], actual: list[_InventoryRow]
) -> Iterator[InventoryFinding]:
    expected_count, actual_count = len(expected), len(actual)
    if not actual:
        yield InventoryFinding("missing_record", item_code, "record_count", expected_count, 0)
    if not expected:
        yield InventoryFinding("unexpected_record", item_code, "record_count", 0, actual_count)
    if expected_count > 1 or actual_count > 1:
        yield InventoryFinding(
            "duplicate_identifier", item_code, "record_count", expected_count, actual_count
        )
    if expected_count == actual_count == 1:
        for field in _COMPARISON_FIELDS:
            expected_value = getattr(expected[0], field)
            actual_value = getattr(actual[0], field)
            if expected_value != actual_value:
                yield InventoryFinding("field_mismatch", item_code, field, expected_value, actual_value)


def _check_integrity(
    item_code: str, source: _Source, rows: list[_InventoryRow]
) -> Iterator[InventoryFinding]:
    rules = (
        (
            "invalid_category_reference", "category_id", "an existing category ID or NULL",
            {row.category_id for row in rows if row.invalid_category},
        ),
        (
            "negative_quantity", "quantity", "a nonnegative quantity or NULL",
            {row.quantity for row in rows if row.quantity is not None and row.quantity < 0},
        ),
        (
            "unsupported_status", "status", _VALID_STATUSES,
            {row.status for row in rows if row.invalid_status},
        ),
    )
    for category, field, expected, invalid_values in rules:
        if invalid_values:
            values = tuple(sorted(invalid_values, key=lambda value: (value is not None, value)))
            yield InventoryFinding(category, item_code, field, expected, values, source)


def reconcile_inventory(connection: sqlite3.Connection) -> InventoryReconciliation:
    """Compare the main database's expected_inventory and actual_inventory tables.

    Both tables supply a non-NULL text item_code and the name, integer quantity,
    status and integer category_id fields. The categories table supplies id.
    Codes and text compare exactly. NULL quantity means unknown and NULL category
    means unassigned. Status must be active or discontinued.

    Field comparison requires exactly one record on each side. Presence, counts,
    and integrity are evaluated even for duplicate codes. Totals sum all known
    quantities, including duplicates and invalid rows, using exact Python integers.
    A snapshot with no known quantities has a NULL total. The function runs one
    read statement and leaves connection and transaction ownership to the caller.
    """
    findings: list[InventoryFinding] = []
    totals: dict[_Source, int | None] = {"expected": None, "actual": None}
    with closing(connection.cursor()) as cursor:
        cursor.row_factory = None
        cursor.execute(_READ_INVENTORY, _VALID_STATUSES)
        records = map(_InventoryRow._make, cursor)
        for item_code, group in groupby(records, key=attrgetter("item_code")):
            rows = list(group)
            expected = [row for row in rows if row.source == "expected"]
            actual = [row for row in rows if row.source == "actual"]
            findings.extend(_compare_item(item_code, expected, actual))
            for source, source_rows in (("expected", expected), ("actual", actual)):
                findings.extend(_check_integrity(item_code, source, source_rows))
                quantities = [row.quantity for row in source_rows if row.quantity is not None]
                if quantities:
                    totals[source] = (totals[source] or 0) + sum(quantities)

    expected_total, actual_total = totals["expected"], totals["actual"]
    if expected_total != actual_total:
        findings.append(
            InventoryFinding("quantity_total_mismatch", None, "quantity", expected_total, actual_total)
        )
    findings.sort(key=lambda finding: (
        finding.category, finding.item_code or "", finding.source or "", finding.field,
    ))
    return InventoryReconciliation(tuple(findings), expected_total, actual_total)
