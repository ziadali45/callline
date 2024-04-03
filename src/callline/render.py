"""Output rendering: tables for humans, JSON for scripts. Format only."""

from __future__ import annotations

import json
from typing import Any

from callline.money import format_cents
from callline.specs import EntitySpec


def as_json(payload: Any) -> str:
    return json.dumps(payload, indent=2, sort_keys=True, default=str)


def _cell(value: object) -> str:
    if value is None:
        return "-"
    return str(value)


def table(rows: list[dict[str, Any]], columns: list[str]) -> str:
    if not rows:
        return "(no rows)"
    widths = {column: len(column) for column in columns}
    for row in rows:
        for column in columns:
            widths[column] = max(widths[column], len(_cell(row.get(column))))
    header = "  ".join(column.ljust(widths[column]) for column in columns)
    lines = [header, "  ".join("-" * widths[column] for column in columns)]
    for row in rows:
        lines.append("  ".join(_cell(row.get(column)).ljust(widths[column]) for column in columns))
    return "\n".join(lines)


def _money_values(spec: EntitySpec, record: dict[str, Any]) -> dict[str, int]:
    return {
        field.name: record[field.name]
        for field in spec.fields
        if field.kind == "money" and isinstance(record.get(field.name), int)
    }


def record_view(spec: EntitySpec, record: dict[str, Any]) -> dict[str, Any]:
    """Money fields render as decimal strings beside their cent values."""
    view = dict(record)
    for name, cents in _money_values(spec, record).items():
        view[f"{name}_display"] = format_cents(cents)
    return view


def record_text(spec: EntitySpec, record: dict[str, Any]) -> str:
    lines = [f"{spec.label} {record['code']} [{record['status']}]"]
    money = _money_values(spec, record)
    for field in spec.fields:
        value = record.get(field.name)
        if field.name in money:
            value = f"{format_cents(money[field.name])} ({money[field.name]} cents)"
        lines.append(f"  {field.name}: {_cell(value)}")
    if record.get("notes"):
        lines.append(f"  notes: {record['notes']}")
    return "\n".join(lines)
