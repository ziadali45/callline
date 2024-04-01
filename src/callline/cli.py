"""Command line surface, derived from the catalogues.

Every entity gets add/list/show/update/transition/delete leaves, every
declared report and action gets a leaf, and system commands cover
init/health/metrics/transfer. Handlers parse, call, and format only;
all rules live in the domain layer.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from callline import __version__, analytics, observability, records, render, transfer
from callline.actions import ACTIONS, run_action
from callline.errors import CalllineError, validation
from callline.money import parse_cents
from callline.registry import ENTITIES, spec_or_fail
from callline.reports import REPORTS, run_report
from callline.specs import ActionSpec, EntitySpec, Field
from callline.store import Store


def _convert(store: Store, field: Field, raw: str) -> object:
    if field.kind == "money":
        return parse_cents(raw, field.name)
    if field.kind in ("int",):
        try:
            return int(raw)
        except ValueError:
            raise validation("bad_type", f"{field.name} {raw!r} is not an integer") from None
    if field.kind == "flag":
        lowered = raw.lower()
        if lowered in ("true", "yes", "1"):
            return True
        if lowered in ("false", "no", "0"):
            return False
        raise validation("bad_type", f"{field.name} {raw!r} is not true or false")
    if field.kind == "ref":
        target = field.ref or ""
        if raw.isdigit():
            return int(raw)
        return records.get_record(store, target, raw)["id"]
    return raw


def _field_args(
    parser: argparse.ArgumentParser, fields: tuple[Field, ...], *, required: bool
) -> None:
    for field in fields:
        flag = f"--{field.name.replace('_', '-')}"
        help_text = f"{field.name} ({field.kind})"
        if field.kind == "choice":
            help_text += f": {', '.join(field.choices)}"
        if field.kind == "ref":
            help_text += f" -> {field.ref} code or id"
        parser.add_argument(
            flag,
            dest=field.name,
            default=None,
            required=required and field.required and field.default is None,
            help=help_text,
        )


def _collect(store: Store, fields: tuple[Field, ...], args: argparse.Namespace) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for field in fields:
        raw = getattr(args, field.name, None)
        if raw is not None:
            values[field.name] = _convert(store, field, raw)
    return values


def _emit(args: argparse.Namespace, payload: Any, text: str) -> int:
    if args.json:
        print(render.as_json(payload))
    else:
        print(text)
    return 0


def _entity_command(store: Store, spec: EntitySpec, args: argparse.Namespace) -> int:
    command = args.entity_command
    if command == "add":
        record = records.create_record(
            store, spec.name, _collect(store, spec.fields, args), args.actor
        )
        return _emit(args, render.record_view(spec, record), render.record_text(spec, record))
    if command == "list":
        rows, total = records.list_records(
            store,
            spec.name,
            status=args.status,
            search=args.search,
            limit=args.limit,
            offset=args.offset,
        )
        payload = {
            "entity": spec.name,
            "total": total,
            "rows": [render.record_view(spec, row) for row in rows],
        }
        columns = ["code", "status", spec.label_field]
        return _emit(args, payload, render.table(rows, columns))
    if command == "show":
        record = records.get_record(store, spec.name, args.key)
        return _emit(args, render.record_view(spec, record), render.record_text(spec, record))
    if command == "update":
        record = records.update_record(
            store, spec.name, args.key, _collect(store, spec.fields, args), args.actor
        )
        return _emit(args, render.record_view(spec, record), render.record_text(spec, record))
    if command == "transition":
        record = records.transition_record(
            store, spec.name, args.key, args.target, args.actor, reason=args.reason or ""
        )
        return _emit(args, render.record_view(spec, record), render.record_text(spec, record))
    if command == "delete":
        record = records.delete_record(store, spec.name, args.key, args.actor)
        return _emit(args, {"deleted": record["code"]}, f"deleted {record['code']}")
    raise validation("unknown_command", f"unknown {spec.name} command {command!r}")


def _report_command(store: Store, args: argparse.Namespace) -> int:
    spec = REPORTS[args.report_name]
    params = {name: getattr(args, name) for name in spec.params}
    result = run_report(store, args.report_name, params)
    if args.json:
        print(render.as_json(result))
    elif result["rows"]:
        print(render.table(result["rows"], list(result["rows"][0])))
    else:
        print("(no rows)")
    return 1 if result["alerts"] else 0


def _action_command(store: Store, spec: ActionSpec, args: argparse.Namespace) -> int:
    params = _collect(store, spec.params, args)
    result = run_action(store, spec.name, params, args.actor)
    return _emit(args, result, render.as_json(result["result"]))


def _system_command(store: Store, args: argparse.Namespace) -> int:
    command = args.command
    if command == "init":
        payload = {
            "database": str(store.path),
            "schema_version": store.schema_version(),
            "entities": len(ENTITIES),
        }
        return _emit(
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
        code = _emit(args, payload, text)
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
        return _emit(args, payload, text)
    if command == "audit":
        rows = store.conn.execute(
            "SELECT id, actor, action, entity, record_id, detail, at "
            "FROM audit_log ORDER BY id DESC LIMIT ?",
            (args.limit,),
        ).fetchall()
        payload = [dict(row) for row in rows]
        return _emit(
            args, payload, render.table(payload, ["id", "actor", "action", "entity", "detail"])
        )
    if command == "export":
        payload = transfer.enrich_ref_codes(store, transfer.export_data(store))
        transfer.write_json_file(Path(args.path), payload)
        total = sum(len(rows) for rows in payload["entities"].values())
        return _emit(
            args, {"exported": total, "path": args.path}, f"exported {total} records to {args.path}"
        )
    if command == "import":
        payload = transfer.read_json_file(Path(args.path))
        result = transfer.import_data(store, payload, args.actor)
        code = _emit(
            args, result, f"created {result['created']}, failures {result['failure_count']}"
        )
        return 1 if result["failure_count"] else code
    if command == "backup":
        result = transfer.backup(store, Path(args.path))
        return _emit(args, result, f"backed up to {args.path} ({result['bytes']} bytes)")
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
        return _emit(args, payload, text)
    if command == "restore":
        result = transfer.restore(store, Path(args.path))
        return _emit(args, result, f"restored from {args.path}")
    raise validation("unknown_command", f"unknown command {command!r}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="callline", description=__doc__)
    parser.add_argument("--db", default="callline.db", help="database path")
    parser.add_argument(
        "--actor", default=None, help="acting operator for audit (required to mutate)"
    )
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--version", action="version", version=f"callline {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    for name in ("init", "health", "metrics", "catalogue"):
        sub.add_parser(name, help=f"{name} the database" if name == "init" else name)
    audit = sub.add_parser("audit", help="recent audit events")
    audit.add_argument("--limit", type=int, default=50)
    analyse = sub.add_parser("analyse", help="staffing analysis for an interval")
    analyse.add_argument("--contacts", type=int, required=True)
    analyse.add_argument("--aht", type=int, required=True, help="average handle seconds")
    analyse.add_argument("--target-pct", type=int, default=80)
    analyse.add_argument("--target-seconds", type=int, default=20)
    analyse.add_argument("--shrinkage-pct", type=int, default=30)
    for name in ("export", "import", "backup", "restore"):
        leaf = sub.add_parser(name, help=f"{name} data")
        leaf.add_argument("path")

    for spec in ENTITIES.values():
        entity_parser = sub.add_parser(spec.name, help=f"{spec.label} records")
        entity_sub = entity_parser.add_subparsers(dest="entity_command", required=True)
        add = entity_sub.add_parser("add", help=f"add a {spec.label}")
        _field_args(add, spec.fields, required=True)
        listing = entity_sub.add_parser("list", help=f"list {spec.label} records")
        listing.add_argument("--status")
        listing.add_argument("--search")
        listing.add_argument("--limit", type=int, default=100)
        listing.add_argument("--offset", type=int, default=0)
        show = entity_sub.add_parser("show", help=f"show a {spec.label}")
        show.add_argument("key")
        update = entity_sub.add_parser("update", help=f"update a {spec.label}")
        update.add_argument("key")
        _field_args(update, spec.fields, required=False)
        transition = entity_sub.add_parser("transition", help=f"move a {spec.label}")
        transition.add_argument("key")
        transition.add_argument("target", choices=list(spec.statuses))
        transition.add_argument("--reason", default="")
        delete = entity_sub.add_parser("delete", help=f"delete a {spec.label}")
        delete.add_argument("key")

    report_parser = sub.add_parser("report", help="declared reports")
    report_sub = report_parser.add_subparsers(dest="report_name", required=True)
    for spec in REPORTS.values():
        leaf = report_sub.add_parser(spec.name, help=spec.title)
        for param in spec.params:
            leaf.add_argument(f"--{param.replace('_', '-')}", dest=param, required=True)

    action_parser = sub.add_parser("action", help="transactional actions")
    action_sub = action_parser.add_subparsers(dest="action_name", required=True)
    for spec in ACTIONS.values():
        leaf = action_sub.add_parser(spec.name, help=spec.title)
        _field_args(leaf, spec.params, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    observability.configure_logging()
    store = None
    mutating = (
        args.command in ENTITIES
        and getattr(args, "entity_command", "") in ("add", "update", "transition", "delete")
    ) or args.command in ("action", "import", "restore")
    if mutating and not (args.actor or "").strip():
        print("error [actor_required]: pass --actor for mutations", file=sys.stderr)
        return 2
    try:
        store = Store.open(args.db, create=args.command == "init")
        if args.command in ENTITIES:
            return _entity_command(store, spec_or_fail(args.command), args)
        if args.command == "report":
            return _report_command(store, args)
        if args.command == "action":
            return _action_command(store, ACTIONS[args.action_name], args)
        return _system_command(store, args)
    except CalllineError as exc:
        observability.log_error(exc.code, exc.message)
        if getattr(args, "json", False):
            print(render.as_json(exc.as_dict()), file=sys.stderr)
        else:
            print(f"error [{exc.code}]: {exc.message}", file=sys.stderr)
        return exc.exit_status
    finally:
        if store is not None:
            store.close()


if __name__ == "__main__":
    raise SystemExit(main())
