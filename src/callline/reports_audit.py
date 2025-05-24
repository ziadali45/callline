"""Audit report declarations derived from entity specs.

One home for the audit shapes every group shares: a status ledger, a
dimension breakdown, a numeric profile, a date horizon, and reference
targets. SQL is built from the declared fields of each entity, with
integer basis-point shares and bound parameters only, so a new entity
gains its audit reports by naming it here instead of copying SQL.
"""

from __future__ import annotations

from callline.registry import ENTITIES
from callline.reports_engine import report
from callline.specs import EntitySpec


def _numeric_totals(spec: EntitySpec) -> str:
    totals = ""
    for field in spec.fields:
        if field.kind in ("int", "money"):
            totals += (
                f", COALESCE(SUM({field.name}),0) AS total_{field.name}"
                f", COALESCE(MAX({field.name}),0) AS max_{field.name}"
            )
    return totals


def _status_ledger(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_status_ledger_audit",
        spec.group,
        f"{entity.replace('_', ' ')} records by status with share and span",
        (
            "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / "
            f"MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp, "
            "MIN(created_at) AS first_created, MAX(created_at) AS last_created, "
            f"COUNT(DISTINCT code) AS codes{_numeric_totals(spec)} "
            f"FROM {entity} GROUP BY status ORDER BY records DESC, status"
        ),
    )


def _dimension(spec: EntitySpec) -> None:
    entity = spec.name
    dimension = next((f for f in spec.fields if f.kind in ("choice", "text")), None)
    if dimension is None:
        return
    name = dimension.name
    report(
        f"{entity}_by_{name}_audit",
        spec.group,
        f"{entity.replace('_', ' ')} records by {name.replace('_', ' ')} and status",
        (
            f"SELECT {name} AS {name}, status, COUNT(*) AS records, "
            f"COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp"
            f"{_numeric_totals(spec)} FROM {entity} "
            f"GROUP BY {name}, status ORDER BY records DESC, {name}, status"
        ),
    )


def _numeric_profile(spec: EntitySpec) -> None:
    entity = spec.name
    numeric = [f.name for f in spec.fields if f.kind in ("int", "money")]
    if not numeric:
        return
    columns = ", ".join(
        f"COALESCE(SUM({name}),0) AS total_{name}, "
        f"COALESCE(SUM({name}),0) * 10 / COUNT(*) AS avg_{name}_x10, "
        f"MIN({name}) AS min_{name}, MAX({name}) AS max_{name}"
        for name in numeric
    )
    report(
        f"{entity}_numeric_profile_audit",
        spec.group,
        f"{entity.replace('_', ' ')} numeric profile by status",
        (
            f"SELECT status, COUNT(*) AS records, {columns} FROM {entity} "
            "GROUP BY status ORDER BY status"
        ),
    )


def _horizon(spec: EntitySpec) -> None:
    entity = spec.name
    dated = next((f.name for f in spec.fields if f.kind in ("date", "stamp")), None)
    if dated is None:
        return
    report(
        f"{entity}_{dated}_horizon_audit",
        spec.group,
        f"{entity.replace('_', ' ')} {dated.replace('_', ' ')} horizon against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            f"SUM(date({dated}) < date(:as_of)) AS before_as_of, "
            f"SUM(date({dated}) = date(:as_of)) AS on_as_of, "
            f"SUM(date({dated}) > date(:as_of) AND "
            f"date({dated}) <= date(:as_of, '+7 days')) AS within_week, "
            f"SUM(date({dated}) > date(:as_of, '+7 days')) AS later, "
            f"MIN(date({dated})) AS earliest, MAX(date({dated})) AS latest "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("before_as_of", 0),
    )


def _references(spec: EntitySpec) -> None:
    entity = spec.name
    refs = spec.ref_fields()
    if not refs:
        return
    joins = " ".join(
        f"LEFT JOIN {field.ref} r{index} ON r{index}.id = t.{field.name}"
        for index, field in enumerate(refs)
    )
    labels = ", ".join(
        f"r{index}.code AS {field.name}_code, r{index}.status AS {field.name}_status"
        for index, field in enumerate(refs)
    )
    grouping = ", ".join(f"r{index}.code, r{index}.status" for index in range(len(refs)))
    report(
        f"{entity}_reference_audit",
        spec.group,
        f"{entity.replace('_', ' ')} reference targets by status",
        (
            f"SELECT t.status AS status, COUNT(*) AS records, {labels}, "
            f"COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp "
            f"FROM {entity} t {joins} GROUP BY t.status, {grouping} "
            "ORDER BY records DESC, t.status"
        ),
    )


def declare_audit(*entities: str) -> None:
    """Declare the five audit shapes for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        _status_ledger(spec)
        _dimension(spec)
        _numeric_profile(spec)
        _horizon(spec)
        _references(spec)


def _ageing(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_ageing_audit",
        spec.group,
        f"{entity.replace('_', ' ')} ageing bands and dwell by status",
        (
            "SELECT status, COUNT(*) AS records, "
            "SUM((unixepoch(:as_of) - unixepoch(created_at)) / 86400 <= 7) AS within_week, "
            "SUM((unixepoch(:as_of) - unixepoch(created_at)) / 86400 BETWEEN 8 AND 30) "
            "AS within_month, "
            "SUM((unixepoch(:as_of) - unixepoch(created_at)) / 86400 BETWEEN 31 AND 90) "
            "AS within_quarter, "
            "SUM((unixepoch(:as_of) - unixepoch(created_at)) / 86400 > 90) AS older, "
            "COALESCE(SUM((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            "AS dwell_hours_total, "
            "COALESCE(MAX((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            f"AS dwell_hours_max FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("older", 0),
    )


def declare_ageing(*entities: str) -> None:
    """Declare ageing-band reports for each named entity."""
    for name in entities:
        _ageing(ENTITIES[name])


def _trend(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_monthly_trend_audit",
        spec.group,
        f"{entity.replace('_', ' ')} monthly creation trend by status",
        (
            "SELECT substr(created_at, 1, 7) AS month, status, COUNT(*) AS records, "
            "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
            f"{entity}),1) AS share_bp, MIN(created_at) AS first_created, "
            f"MAX(created_at) AS last_created FROM {entity} "
            "GROUP BY month, status ORDER BY month, status"
        ),
    )


def declare_trend(*entities: str) -> None:
    """Declare monthly-trend reports for each named entity."""
    for name in entities:
        _trend(ENTITIES[name])

