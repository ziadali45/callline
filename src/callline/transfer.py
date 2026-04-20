"""Export, import, backup, and restore.

Export is a JSON document keyed by entity with records in id order.
Import validates the merged record at its imported status, remaps
references through the codes already present or created earlier in the
file, and reports per-row failures without aborting the whole file;
a crash still rolls the transaction back. Backup stages beside the
destination and replaces atomically; restore verifies integrity and
schema version before swapping, and never closes the caller's store.
"""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

from callline import records
from callline.errors import CalllineError, environment, validation
from callline.registry import ENTITIES
from callline.store import SCHEMA_VERSION, Store

EXPORT_FORMAT = "callline-export"
EXPORT_VERSION = 1


def export_data(store: Store) -> dict[str, Any]:
    data: dict[str, Any] = {}
    for name, spec in ENTITIES.items():
        rows = store.conn.execute(f"SELECT * FROM {spec.table} ORDER BY id").fetchall()
        data[name] = [dict(row) for row in rows]
    return {
        "format": EXPORT_FORMAT,
        "version": EXPORT_VERSION,
        "schema_version": store.schema_version(),
        "entities": data,
    }


def write_json_file(path: Path, payload: dict[str, Any]) -> None:
    staged = path.with_suffix(path.suffix + ".tmp")
    try:
        staged.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        os.chmod(staged, 0o600)
        os.replace(staged, path)
    except OSError as exc:
        staged.unlink(missing_ok=True)
        raise environment("export_unwritable", f"cannot write {path}: {exc}") from exc


def read_json_file(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise environment("import_unreadable", f"{path} is not UTF-8 text") from exc
    except OSError as exc:
        raise environment("import_unreadable", f"cannot read {path}: {exc}") from exc
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise environment("bad_export", f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("format") != EXPORT_FORMAT:
        raise validation("bad_export", f"{path} is not a {EXPORT_FORMAT} document")
    if payload.get("version") != EXPORT_VERSION:
        raise validation("bad_export", f"unsupported export version {payload.get('version')!r}")
    return payload


def _code_index(store: Store) -> dict[str, dict[str, int]]:
    index: dict[str, dict[str, int]] = {}
    for name, spec in ENTITIES.items():
        rows = store.conn.execute(f"SELECT id, code FROM {spec.table}").fetchall()
        index[name] = {row["code"]: row["id"] for row in rows}
    return index


def import_data(store: Store, payload: dict[str, Any], actor: str) -> dict[str, Any]:
    if payload.get("schema_version") not in (None, SCHEMA_VERSION):
        raise validation("bad_export", "export schema version is not supported")
    if set(payload) - {"format", "version", "schema_version", "entities"}:
        raise validation("bad_export", "export has unknown top-level fields")
    entities = payload.get("entities")
    if not isinstance(entities, dict):
        raise validation("bad_export", "export has no entities object")
    created = 0
    failures: list[dict[str, Any]] = []
    with store.write():
        index = _code_index(store)
        # Two passes: plain records first is impossible in general (refs
        # point every way), so iterate until no progress, then report
        # the rows whose references never resolved.
        pending: list[tuple[str, dict[str, Any]]] = []
        for name, rows in entities.items():
            if name not in ENTITIES:
                failures.append({"entity": name, "code": None, "error": "unknown_entity"})
                continue
            if not isinstance(rows, list):
                failures.append({"entity": name, "code": None, "error": "bad_export"})
                continue
            for row in rows:
                if isinstance(row, dict):
                    pending.append((name, row))
                else:
                    failures.append({"entity": name, "code": None, "error": "bad_row"})
        # Order by reference depth so most rows resolve on the first
        # pass instead of rescanning the pending list per layer.
        depth: dict[str, int] = {}

        def entity_depth(name: str, seen: frozenset[str]) -> int:
            if name in depth:
                return depth[name]
            if name in seen:
                return 0
            refs = [
                field.ref
                for field in ENTITIES[name].ref_fields()
                if field.ref and field.ref != name
            ]
            value = 1 + max((entity_depth(ref, seen | {name}) for ref in refs), default=-1)
            depth[name] = value
            return value

        pending.sort(key=lambda item: entity_depth(item[0], frozenset()))
        progress = True
        while pending and progress:
            progress = False
            remaining: list[tuple[str, dict[str, Any]]] = []
            for name, row in pending:
                outcome = _import_row(store, name, row, index, actor)
                if outcome == "created":
                    created += 1
                    progress = True
                elif outcome == "deferred":
                    remaining.append((name, row))
                else:
                    failures.append(outcome)
                    progress = True
            pending = remaining
        for name, row in pending:
            failures.append(
                {"entity": name, "code": row.get("code"), "error": "unresolved_reference"}
            )
    return {"created": created, "failures": failures, "failure_count": len(failures)}


def _import_row(
    store: Store, name: str, row: dict[str, Any], index: dict[str, dict[str, int]], actor: str
) -> Any:
    spec = ENTITIES[name]
    code = row.get("code")
    if code is not None and not isinstance(code, str):
        return {"entity": name, "code": None, "error": "bad_code"}
    allowed = (
        {f.name for f in spec.fields}
        | {"code", "status", "notes", "id", "created_at", "updated_at"}
        | {f"{f.name}_code" for f in spec.ref_fields()}
    )
    if set(row) - allowed:
        return {"entity": name, "code": code, "error": "unknown_field"}
    if code in index[name]:
        return {"entity": name, "code": code, "error": "duplicate_code"}
    values: dict[str, Any] = {}
    for field in spec.fields:
        raw = row.get(field.name)
        if field.kind == "ref" and raw is not None:
            # Exported refs are ids in the source database; resolve via
            # the source code carried alongside as <field>_code when the
            # exporter wrote it, else defer until the target exists.
            target_code = row.get(f"{field.name}_code")
            if target_code is None:
                return "deferred"
            resolved = index[field.ref or ""].get(str(target_code))
            if resolved is None:
                return "deferred"
            values[field.name] = resolved
        else:
            values[field.name] = raw
    values["notes"] = row.get("notes") or ""
    try:
        with store.savepoint("import_row"):
            created = records.create_record(
                store,
                name,
                values,
                actor,
                status=row.get("status") or spec.initial_status,
                code=str(code) if code else None,
            )
    except CalllineError as exc:
        return {"entity": name, "code": code, "error": exc.code, "message": exc.message}
    except sqlite3.Error as exc:
        return {"entity": name, "code": code, "error": "database_error", "message": str(exc)}
    index[name][created["code"]] = created["id"]
    return "created"


def enrich_ref_codes(store: Store, payload: dict[str, Any]) -> dict[str, Any]:
    """Add ``<field>_code`` beside each reference so imports can remap."""
    index = _code_index(store)
    by_id = {name: {v: k for k, v in codes.items()} for name, codes in index.items()}
    for name, rows in payload["entities"].items():
        spec = ENTITIES[name]
        for row in rows:
            for field in spec.ref_fields():
                target = row.get(field.name)
                if target is not None:
                    row[f"{field.name}_code"] = by_id[field.ref or ""].get(target)
    return payload


def backup(store: Store, destination: Path) -> dict[str, Any]:
    staged = destination.with_suffix(destination.suffix + ".tmp")
    try:
        target = sqlite3.connect(staged)
        try:
            store.conn.backup(target)
        finally:
            target.close()
        os.chmod(staged, 0o600)
        os.replace(staged, destination)
    except (sqlite3.Error, OSError) as exc:
        staged.unlink(missing_ok=True)
        raise environment("backup_unwritable", f"cannot back up to {destination}: {exc}") from exc
    return {"backup": str(destination), "bytes": destination.stat().st_size}


def restore(store: Store, source: Path) -> dict[str, Any]:
    if not source.exists():
        raise environment("backup_missing", f"backup {source} does not exist")
    if source.stat().st_size == 0:
        raise environment("backup_corrupt", f"backup {source} is empty")
    probe_conn = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
    try:
        integrity = probe_conn.execute("PRAGMA integrity_check").fetchone()
        if not integrity or integrity[0] != "ok":
            raise environment("backup_corrupt", f"backup {source} fails integrity check")
        tables = {
            row[0]
            for row in probe_conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
        if "schema_meta" not in tables or not {spec.table for spec in ENTITIES.values()} <= tables:
            raise environment("backup_corrupt", f"backup {source} is not a Callline database")
        row = probe_conn.execute("SELECT value FROM schema_meta WHERE key = 'version'").fetchone()
        version = int(row[0]) if row else 0
        if version > SCHEMA_VERSION:
            raise environment(
                "schema_too_new", f"backup schema {version} exceeds supported {SCHEMA_VERSION}"
            )
    except sqlite3.Error as exc:
        raise environment("backup_corrupt", f"backup {source} is unreadable: {exc}") from exc
    finally:
        probe_conn.close()
    staged = store.path.with_suffix(store.path.suffix + ".restore-tmp")
    try:
        source_conn = sqlite3.connect(source)
        try:
            staged_conn = sqlite3.connect(staged)
            try:
                source_conn.backup(staged_conn)
            finally:
                staged_conn.close()
        finally:
            source_conn.close()
        os.chmod(staged, 0o600)
        # Close the live handle, drop stale WAL sidecars so they
        # cannot replay over the restored file, replace beside it,
        # then reopen so the store object stays usable.
        store.conn.close()
        try:
            for suffix in ("-wal", "-shm"):
                Path(f"{store.path}{suffix}").unlink(missing_ok=True)
            os.replace(staged, store.path)
        finally:
            # Reopen whatever file is live now — restored or original —
            # so a failed replace never leaves a dead handle behind.
            store.conn = Store.open(store.path).conn
    except (sqlite3.Error, OSError) as exc:
        staged.unlink(missing_ok=True)
        raise environment("restore_unwritable", f"cannot restore {source}: {exc}") from exc
    return {"restored_from": str(source), "schema_version": store.schema_version()}
