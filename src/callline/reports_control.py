"""Control report declarations derived from entity specs.

One home for the control shapes every group shares: choice mix,
numeric span, date window, label duplicates, reference status mix,
and dwell bands. SQL is built from declared fields with bound
parameters only, so a new entity gains its control reports by naming
it in its group module instead of copying SQL.
"""

from __future__ import annotations

from callline.registry import ENTITIES, group_entities
from callline.reports_engine import report
from callline.specs import EntitySpec


def _choice_mix(spec: EntitySpec) -> None:
    entity = spec.name
    choice = next((field for field in spec.fields if field.kind == "choice"), None)
    if choice is None:
        sql = (
            "SELECT status, COUNT(*) AS records, 0 AS choices_declared "
            f"FROM {entity} GROUP BY status ORDER BY status"
        )
    else:
        sql = (
            f"SELECT {choice.name} AS {choice.name}, status, COUNT(*) AS records, "
            f"COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp "
            f"FROM {entity} GROUP BY {choice.name}, status "
            f"ORDER BY {choice.name}, status"
        )
    report(
        f"{entity}_choice_mix_control",
        spec.group,
        f"{entity.replace('_', ' ')} choice mix control",
        sql,
    )


def _numeric_span(spec: EntitySpec) -> None:
    entity = spec.name
    columns = "".join(
        f", COALESCE(SUM({field.name}),0) AS total_{field.name}"
        f", COALESCE(MAX({field.name}),0) - COALESCE(MIN({field.name}),0) AS span_{field.name}"
        f", COALESCE(SUM({field.name} = 0),0) AS zero_{field.name}"
        f", SUM({field.name} IS NULL) AS missing_{field.name}"
        for field in spec.fields
        if field.kind in ("int", "money")
    )
    report(
        f"{entity}_numeric_span_control",
        spec.group,
        f"{entity.replace('_', ' ')} numeric span control by status",
        (
            f"SELECT status, COUNT(*) AS records{columns} FROM {entity} "
            "GROUP BY status ORDER BY status"
        ),
    )


def _date_window(spec: EntitySpec) -> None:
    entity = spec.name
    dated = next((field.name for field in spec.fields if field.kind in ("date", "stamp")), None)
    if dated is None:
        sql = (
            "SELECT status, COUNT(*) AS records, 0 AS dated_fields "
            f"FROM {entity} GROUP BY status ORDER BY status"
        )
        report(
            f"{entity}_date_window_control",
            spec.group,
            f"{entity.replace('_', ' ')} date window control",
            sql,
        )
        return
    report(
        f"{entity}_date_window_control",
        spec.group,
        f"{entity.replace('_', ' ')} {dated.replace('_', ' ')} window control against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            f"SUM(date({dated}) < date(:as_of)) AS before_as_of, "
            f"SUM(date({dated}) BETWEEN date(:as_of) AND date(:as_of, '+30 days')) "
            "AS within_30d, "
            f"SUM(date({dated}) > date(:as_of, '+30 days') AND "
            f"date({dated}) <= date(:as_of, '+90 days')) AS within_90d, "
            f"SUM(date({dated}) > date(:as_of, '+90 days')) AS later, "
            f"SUM({dated} IS NULL) AS missing, MIN(date({dated})) AS earliest, "
            f"MAX(date({dated})) AS latest FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _label_duplicates(spec: EntitySpec) -> None:
    entity = spec.name
    label = spec.label_field
    report(
        f"{entity}_label_duplicates_control",
        spec.group,
        f"{entity.replace('_', ' ')} label duplicate control by status",
        (
            "SELECT status, COUNT(*) AS records, "
            f"COUNT(DISTINCT {label}) AS distinct_labels, "
            f"COUNT({label}) - COUNT(DISTINCT {label}) AS duplicate_labels, "
            f"COALESCE(MIN(LENGTH({label})),0) AS shortest_label, "
            f"COALESCE(MAX(LENGTH({label})),0) AS longest_label, "
            f"SUM({label} IS NULL OR {label} = '') AS blank_labels "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("duplicate_labels", 0),
    )


def _ref_status_mix(spec: EntitySpec) -> None:
    entity = spec.name
    refs = spec.ref_fields()
    if not refs:
        report(
            f"{entity}_ref_status_mix_control",
            spec.group,
            f"{entity.replace('_', ' ')} reference status mix control",
            (
                "SELECT status, COUNT(*) AS records, 0 AS refs_declared "
                f"FROM {entity} GROUP BY status ORDER BY status"
            ),
        )
        return
    field = refs[0]
    report(
        f"{entity}_ref_status_mix_control",
        spec.group,
        f"{entity.replace('_', ' ')} {field.name} target status mix control",
        (
            f"SELECT t.status AS status, r.status AS {field.name}_status, "
            "COUNT(*) AS records, COUNT(DISTINCT r.id) AS targets "
            f"FROM {entity} t LEFT JOIN {field.ref} r ON r.id = t.{field.name} "
            f"GROUP BY t.status, r.status ORDER BY t.status, r.status"
        ),
    )


def _dwell_bands(spec: EntitySpec) -> None:
    entity = spec.name
    dwell = "(unixepoch(updated_at) - unixepoch(created_at)) / 3600"
    report(
        f"{entity}_dwell_bands_control",
        spec.group,
        f"{entity.replace('_', ' ')} dwell band control by status",
        (
            "SELECT status, COUNT(*) AS records, "
            f"SUM({dwell} <= 0) AS same_hour, "
            f"SUM({dwell} BETWEEN 1 AND 24) AS within_day, "
            f"SUM({dwell} BETWEEN 25 AND 168) AS within_week, "
            f"SUM({dwell} > 168) AS over_week, "
            f"COALESCE(MAX({dwell}),0) AS dwell_hours_max "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def declare_control_reports(*entities: str) -> None:
    """Declare the six control shapes for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        _choice_mix(spec)
        _numeric_span(spec)
        _date_window(spec)
        _label_duplicates(spec)
        _ref_status_mix(spec)
        _dwell_bands(spec)


def declare_group_control(group: str) -> None:
    """Declare the six control shapes for every entity in one group."""
    declare_control_reports(*group_entities(group))
