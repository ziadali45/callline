"""Declared reports: literal SQL, bound parameters, shaped output.

Each report is a :class:`ReportSpec` with literal SQL written at
declaration time. The engine binds declared parameters, runs the query,
and shapes rows; an ``alert_column`` above its threshold marks the
answer partial (exit 1) instead of silently succeeding.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from callline.errors import validation
from callline.specs import ReportSpec
from callline.store import Store

REPORTS: dict[str, ReportSpec] = {}

# Declared parameter kinds, one home: coercion follows this table,
# never the parameter name. A report introducing a new parameter
# declares its kind here; undeclared parameters bind as text.
PARAM_KINDS = {
    "as_of": "date",
    "until": "date",
    "on_date": "date",
    "from_date": "date",
    "until_date": "date",
    "within_days": "int",
    "below": "int",
    "class": "text",
}


def declare(spec: ReportSpec) -> ReportSpec:
    if spec.name in REPORTS:
        raise ValueError(f"duplicate report {spec.name}")
    REPORTS[spec.name] = spec
    return spec


def report(
    name: str,
    group: str,
    title: str,
    sql: str,
    *,
    alert: tuple[str, float] | None = None,
) -> ReportSpec:
    """Declare a report in one call; the alert pair travels together."""
    column, above = alert if alert else (None, None)
    return declare(ReportSpec(name, group, title, sql, alert_column=column, alert_above=above))


def report_or_fail(name: str) -> ReportSpec:
    spec = REPORTS.get(name)
    if spec is None:
        raise validation("unknown_report", f"unknown report {name!r}")
    return spec


def run_report(store: Store, name: str, params: dict[str, object] | None = None) -> dict[str, Any]:
    spec = report_or_fail(name)
    supplied = params or {}
    unknown = set(supplied) - set(spec.params)
    if unknown:
        raise validation(
            "unknown_param", f"report {name} has no parameter(s): {', '.join(sorted(unknown))}"
        )
    missing = [p for p in spec.params if p not in supplied]
    if missing:
        raise validation("missing_param", f"report {name} needs: {', '.join(missing)}")
    bound: dict[str, object] = {}
    for key, value in supplied.items():
        if PARAM_KINDS.get(key) == "int":
            if isinstance(value, bool) or not isinstance(value, (int, str)):
                raise validation("bad_param", f"report {name} parameter {key} must be an integer")
            try:
                number = int(value)
            except ValueError:
                raise validation(
                    "bad_param", f"report {name} parameter {key} must be an integer"
                ) from None
            if not 0 <= number <= 1_000_000_000:
                raise validation("bad_param", f"report {name} parameter {key} is out of range")
            bound[key] = number
        elif PARAM_KINDS.get(key) == "date":
            try:
                date.fromisoformat(str(value))
            except ValueError:
                try:
                    datetime.fromisoformat(str(value).replace("Z", "+00:00"))
                except ValueError:
                    raise validation(
                        "bad_date", f"report {name} parameter {key} must be an ISO date"
                    ) from None
            bound[key] = str(value)
        else:
            bound[key] = value
    rows = [dict(row) for row in store.conn.execute(spec.sql, bound).fetchall()]
    alerts = 0
    if spec.alert_column and spec.alert_above is not None:
        for row in rows:
            value = row.get(spec.alert_column)
            if isinstance(value, (int, float)) and value > spec.alert_above:
                alerts += 1
    return {
        "report": spec.name,
        "title": spec.title,
        "rows": rows,
        "row_count": len(rows),
        "alerts": alerts,
    }
