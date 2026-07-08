"""System leaves: init, health, metrics, catalogue, audit, transfer."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path
from typing import Any

from callline import analytics, observability, render, transfer
from callline.actions import ACTIONS
from callline.errors import validation
from callline.registry import ENTITIES
from callline.reports import REPORTS
from callline.store import Store

Emit = Callable[[argparse.Namespace, Any, str], int]


def system_command(store: Store, args: argparse.Namespace, emit: Emit) -> int:
    command = args.command
    if command == "init":
        payload = {
            "database": str(store.path),
            "schema_version": store.schema_version(),
            "entities": len(ENTITIES),
        }
        return emit(
            args,
            payload,
            f"initialised {store.path} (schema {store.schema_version()}, {len(ENTITIES)} entities)",
        )
    if command == "health":
        payload = observability.health(store)
        text = (
            f"status {payload['status']} schema {payload['schema_version']} "
            f"records {payload['records']}"
        )
        code = emit(args, payload, text)
        return code if payload["status"] == "ok" else 1
    if command == "metrics":
        print(observability.metrics_text(store), end="")
        return 0
    if command == "catalogue":
        payload = {
            "entities": {
                name: {"group": spec.group, "statuses": list(spec.statuses)}
                for name, spec in ENTITIES.items()
            },
            "reports": sorted(REPORTS),
            "actions": sorted(ACTIONS),
        }
        text = f"{len(ENTITIES)} entities, {len(REPORTS)} reports, {len(ACTIONS)} actions"
        return emit(args, payload, text)
    if command == "audit":
        if not 1 <= args.limit <= 1000:
            raise validation("bad_limit", "audit --limit must be between 1 and 1000")
        rows = store.conn.execute(
            "SELECT id, actor, action, entity, record_id, detail, at "
            "FROM audit_log ORDER BY id DESC LIMIT ?",
            (args.limit,),
        ).fetchall()
        audit_rows = [dict(row) for row in rows]
        return emit(
            args,
            audit_rows,
            render.table(audit_rows, ["id", "actor", "action", "entity", "detail"]),
        )
    if command == "export":
        payload = transfer.enrich_ref_codes(store, transfer.export_data(store))
        transfer.write_json_file(Path(args.path), payload)
        entities = payload["entities"]
        total = sum(len(rows) for rows in entities.values()) if isinstance(entities, dict) else 0
        return emit(
            args, {"exported": total, "path": args.path}, f"exported {total} records to {args.path}"
        )
    if command == "import":
        payload = transfer.read_json_file(Path(args.path))
        result = transfer.import_data(store, payload, args.actor)
        code = emit(
            args, result, f"created {result['created']}, failures {result['failure_count']}"
        )
        return 1 if result["failure_count"] else code
    if command == "backup":
        result = transfer.backup(store, Path(args.path))
        return emit(args, result, f"backed up to {args.path} ({result['bytes']} bytes)")
    if command == "analyse":
        agents = analytics.agents_for_service_level(
            args.contacts, args.aht, args.target_pct, args.target_seconds
        )
        roster = analytics.shrinkage(agents, args.shrinkage_pct)
        payload = {
            "contacts": args.contacts,
            "aht_seconds": args.aht,
            "erlangs": round(analytics.traffic_erlangs(args.contacts, args.aht), 2),
            "agents": agents,
            "roster_with_shrinkage": roster,
            "predicted_service_level": analytics.service_level_erlang(
                args.contacts, args.aht, agents, args.target_seconds
            ),
        }
        text = (
            f"{payload['erlangs']} erlangs needs {agents} agents "
            f"({roster} rostered with shrinkage) for "
            f"{payload['predicted_service_level']}% in {args.target_seconds}s"
        )
        return emit(args, payload, text)
    if command == "restore":
        result = transfer.restore(store, Path(args.path))
        return emit(args, result, f"restored from {args.path}")
    raise validation("unknown_command", f"unknown command {command!r}")
