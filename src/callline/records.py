"""Validated record writes and reads over the entity catalogue.

Values arrive typed (from the CLI parser or import) and are checked
against the declaration: unknown fields, missing required values, bad
choices, out-of-range numbers, dangling references, and uniqueness all
refuse loudly before anything is written. Cross-entity validators then
run on the merged record inside the same transaction.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from callline import (
    clock,
    validators_ops,  # noqa: F401  (registers ops validators)
)
from callline.errors import conflict, not_found, validation
from callline.registry import ENTITIES, spec_or_fail
from callline.specs import EntitySpec, Field
from callline.store import Store
from callline.validators import ValidatorContext, run_validators

Record = dict[str, Any]
RESERVED = ("id", "code", "status", "notes", "created_at", "updated_at")


def _check_value(spec: EntitySpec, field: Field, value: object) -> object:
    if value is None:
        if field.required and field.default is None:
            raise validation("missing_field", f"{spec.name}.{field.name} is required")
        return field.default
    if field.kind in ("int", "money", "ref"):
        if isinstance(value, bool) or not isinstance(value, int):
            raise validation("bad_type", f"{spec.name}.{field.name} must be an integer")
        if field.minimum is not None and value < field.minimum:
            raise validation(
                "out_of_range", f"{spec.name}.{field.name} {value} is below {field.minimum}"
            )
        if field.maximum is not None and value > field.maximum:
            raise validation(
                "out_of_range", f"{spec.name}.{field.name} {value} exceeds {field.maximum}"
            )
        if abs(value) > 1_000_000_000_000:
            raise validation("out_of_range", f"{spec.name}.{field.name} is out of range")
        return value
    if field.kind == "flag":
        if isinstance(value, bool):
            return int(value)
        if type(value) is int and value in (0, 1):
            return value
        raise validation("bad_type", f"{spec.name}.{field.name} must be true or false")
    if not isinstance(value, str) or not value.strip():
        raise validation("bad_type", f"{spec.name}.{field.name} must be non-blank text")
    text = value.strip()
    if field.kind == "choice" and text not in field.choices:
        raise validation(
            "bad_choice",
            f"{spec.name}.{field.name} {text!r} is not one of {', '.join(field.choices)}",
        )
    if field.kind == "date" and clock.parse_date(text) is None:
        raise validation("bad_date", f"{spec.name}.{field.name} {text!r} is not a date")
    if field.kind == "stamp" and clock.parse_stamp(text) is None:
        raise validation("bad_stamp", f"{spec.name}.{field.name} {text!r} is not a timestamp")
    return text


def _prepare(spec: EntitySpec, values: Record, existing: Record | None) -> Record:
    unknown = set(values) - {f.name for f in spec.fields} - {"notes"}
    if unknown:
        raise validation(
            "unknown_field", f"{spec.name} has no field(s): {', '.join(sorted(unknown))}"
        )
    merged: Record = dict(existing) if existing else {}
    merged.update(values)
    prepared: Record = {}
    for field in spec.fields:
        raw = merged.get(field.name)
        prepared[field.name] = _check_value(spec, field, raw)
    notes = merged.get("notes") or ""
    if not isinstance(notes, str):
        raise validation("bad_type", f"{spec.name}.notes must be text")
    prepared["notes"] = notes
    return prepared


def _check_refs(store: Store, spec: EntitySpec, prepared: Record) -> None:
    # One UNION ALL existence check for every declared reference.
    checks = [
        (field, prepared[field.name])
        for field in spec.ref_fields()
        if prepared.get(field.name) is not None
    ]
    if not checks:
        return
    sql = " UNION ALL ".join(
        f"SELECT {index} AS slot, COUNT(*) AS n FROM {field.ref} WHERE id = ?"
        for index, (field, _target) in enumerate(checks)
    )
    found = {
        row["slot"]: row["n"]
        for row in store.conn.execute(sql, tuple(target for _f, target in checks))
    }
    for index, (field, target_id) in enumerate(checks):
        if not found.get(index):
            raise validation(
                "bad_reference",
                f"{spec.name}.{field.name} references missing {field.ref} {target_id}",
            )


def _check_unique(store: Store, spec: EntitySpec, prepared: Record, record_id: int | None) -> None:
    for columns in spec.unique:
        where = " AND ".join(f"{column} IS ?" for column in columns)
        params = (*(prepared[column] for column in columns), record_id)
        row = store.conn.execute(
            f"SELECT code FROM {spec.table} WHERE {where} AND id IS NOT ?", params
        ).fetchone()
        if row is not None:
            raise conflict(
                "duplicate_value",
                f"{spec.name} {row['code']} already has the same {', '.join(columns)}",
            )


def _validate(store: Store, spec: EntitySpec, prepared: Record, existing: Record | None) -> None:
    _check_refs(store, spec, prepared)
    _check_unique(store, spec, prepared, existing["id"] if existing else None)
    context_values = dict(prepared)
    if existing:
        context_values["id"] = existing["id"]
        context_values["status"] = existing["status"]
    run_validators(ValidatorContext(store, spec, context_values, existing))


def get_record(store: Store, entity: str, key: object) -> Record:
    spec = spec_or_fail(entity)
    # A numeric-looking code wins over the id it resembles.
    row = store.conn.execute(f"SELECT * FROM {spec.table} WHERE code = ?", (str(key),)).fetchone()
    if row is None and (isinstance(key, int) or str(key).isdigit()):
        numeric = int(str(key))
        if numeric <= 1_000_000_000_000:
            row = store.conn.execute(
                f"SELECT * FROM {spec.table} WHERE id = ?", (numeric,)
            ).fetchone()
    if row is None:
        raise not_found(spec.label, key)
    return dict(row)


def create_record(
    store: Store,
    entity: str,
    values: Record,
    actor: str,
    *,
    status: str | None = None,
    code: str | None = None,
) -> Record:
    spec = spec_or_fail(entity)
    prepared = _prepare(spec, values, None)
    chosen_status = status or spec.initial_status
    if chosen_status not in spec.statuses:
        raise validation("bad_status", f"{spec.name} has no status {chosen_status!r}")
    with store.write():
        _validate(store, spec, prepared, None)
        record_code = code or store.next_code(spec.prefix)
        columns = ["code", "status", *prepared, "created_at", "updated_at"]
        stamp = clock.stamp()
        params = [record_code, chosen_status, *prepared.values(), stamp, stamp]
        placeholders = ", ".join("?" for _ in columns)
        try:
            cursor = store.conn.execute(
                f"INSERT INTO {spec.table} ({', '.join(columns)}) VALUES ({placeholders})",
                params,
            )
        except sqlite3.IntegrityError as exc:
            raise conflict("duplicate_value", f"{spec.name} conflicts with existing data") from exc
        record_id = int(cursor.lastrowid or 0)
        store.audit(actor, "create", spec.name, record_id, record_code)
    return get_record(store, entity, record_id)


def update_record(store: Store, entity: str, key: object, values: Record, actor: str) -> Record:
    spec = spec_or_fail(entity)
    with store.write():
        existing = get_record(store, entity, key)
        prepared = _prepare(spec, values, existing)
        _validate(store, spec, prepared, existing)
        assignments = ", ".join(f"{name} = ?" for name in prepared)
        try:
            store.conn.execute(
                f"UPDATE {spec.table} SET {assignments}, updated_at = ? WHERE id = ?",
                [*prepared.values(), clock.stamp(), existing["id"]],
            )
        except sqlite3.IntegrityError as exc:
            raise conflict("duplicate_value", f"{spec.name} conflicts with existing data") from exc
        store.audit(actor, "update", spec.name, existing["id"], existing["code"])
    return get_record(store, entity, existing["id"])


def transition_record(
    store: Store, entity: str, key: object, target: str, actor: str, *, reason: str = ""
) -> Record:
    spec = spec_or_fail(entity)
    if target not in spec.statuses:
        raise validation("bad_status", f"{spec.name} has no status {target!r}")
    with store.write():
        existing = get_record(store, entity, key)
        allowed = spec.transitions.get(existing["status"])
        if allowed is None:
            raise validation(
                "bad_status",
                f"{spec.name} {existing['code']} has unknown status {existing['status']!r}",
            )
        if target not in allowed:
            raise conflict(
                "bad_transition",
                f"{spec.name} {existing['code']} cannot move {existing['status']} -> {target}",
            )
        prepared = _prepare(spec, {}, existing)
        context = dict(prepared, id=existing["id"], status=target)
        _check_refs(store, spec, prepared)
        run_validators(ValidatorContext(store, spec, context, existing))
        notes = existing["notes"]
        if reason:
            entry = f"[{clock.stamp()}] {existing['status']}->{target}: {reason}"
            notes = f"{notes}\n{entry}".strip()
        store.conn.execute(
            f"UPDATE {spec.table} SET status = ?, notes = ?, updated_at = ? WHERE id = ?",
            (target, notes, clock.stamp(), existing["id"]),
        )
        store.audit(
            actor,
            "transition",
            spec.name,
            existing["id"],
            f"{existing['code']} {existing['status']}->{target}",
        )
    return get_record(store, entity, existing["id"])


def delete_record(store: Store, entity: str, key: object, actor: str) -> Record:
    spec = spec_or_fail(entity)
    with store.write():
        existing = get_record(store, entity, key)
        # Refuse while other records point here; retiring via lifecycle
        # is the normal path, deletion is for mistakes.
        referrers = [
            (other, field)
            for other in ENTITIES.values()
            for field in other.ref_fields()
            if field.ref == spec.name
        ]
        if referrers:
            sql = " UNION ALL ".join(
                f"SELECT {index} AS slot, COUNT(*) AS n FROM {other.table} WHERE {field.name} = ?"
                for index, (other, field) in enumerate(referrers)
            )
            counts = {
                row["slot"]: row["n"]
                for row in store.conn.execute(sql, (existing["id"],) * len(referrers))
            }
            for index, (other, _field) in enumerate(referrers):
                if counts.get(index):
                    raise conflict(
                        "in_use",
                        f"{spec.name} {existing['code']} is referenced by {other.name}",
                    )
        store.conn.execute(f"DELETE FROM {spec.table} WHERE id = ?", (existing["id"],))
        store.audit(actor, "delete", spec.name, existing["id"], existing["code"])
    return existing


def list_records(
    store: Store,
    entity: str,
    *,
    status: str | None = None,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> tuple[list[Record], int]:
    spec = spec_or_fail(entity)
    if limit < 1 or limit > 1000 or offset < 0:
        raise validation("bad_page", "limit must be 1..1000 and offset non-negative")
    clauses: list[str] = []
    params: list[object] = []
    if status is not None:
        if status not in spec.statuses:
            raise validation("bad_status", f"{spec.name} has no status {status!r}")
        clauses.append("status = ?")
        params.append(status)
    if search:
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        clauses.append(
            f"(CAST({spec.label_field} AS TEXT) LIKE ? ESCAPE '\\' OR code LIKE ? ESCAPE '\\')"
        )
        params.extend([f"%{escaped}%", f"%{escaped}%"])
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    total = store.conn.execute(f"SELECT COUNT(*) AS n FROM {spec.table}{where}", params).fetchone()[
        "n"
    ]
    rows = store.conn.execute(
        f"SELECT * FROM {spec.table}{where} ORDER BY id LIMIT ? OFFSET ?",
        [*params, limit, offset],
    ).fetchall()
    return [dict(row) for row in rows], int(total)
