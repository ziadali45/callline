"""Second profile shapes derived from entity specs.

Lifecycle dwell, label text span, flag mix, date span, numeric bands,
and status age: each declared once here from declared fields, with
bound parameters only, instead of copied per-group SQL.
"""

from __future__ import annotations

from callline.registry import ENTITIES
from callline.reports_engine import report
from callline.specs import EntitySpec


def _lifecycle(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_lifecycle_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} lifecycle dwell and share by status",
        (
            "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / "
            f"MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp, "
            "COALESCE(SUM((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            "AS dwell_hours_total, "
            "COALESCE(MAX((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            "AS dwell_hours_max, COALESCE(SUM(length(notes)),0) AS note_chars, "
            f"COUNT(DISTINCT code) AS codes FROM {entity} "
            "GROUP BY status ORDER BY records DESC, status"
        ),
    )


def _text_span(spec: EntitySpec) -> None:
    entity = spec.name
    label = spec.label_field
    if label not in {field.name for field in spec.fields}:
        label = "code"
    report(
        f"{entity}_text_span_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} label text span by status",
        (
            "SELECT status, COUNT(*) AS records, "
            f"COUNT(DISTINCT {label}) AS distinct_labels, "
            f"COALESCE(MIN(length({label})),0) AS shortest_label, "
            f"COALESCE(MAX(length({label})),0) AS longest_label, "
            f"COALESCE(SUM(length({label})),0) * 10 / COUNT(*) AS avg_label_x10, "
            f"COALESCE(SUM(length({label}) <= 8),0) AS short_labels, "
            f"COALESCE(SUM(length({label}) > 24),0) AS long_labels "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _flag_mix(spec: EntitySpec) -> None:
    entity = spec.name
    flags = [field.name for field in spec.fields if field.kind == "flag"]
    columns = "".join(
        f", SUM({name} = 1) AS {name}_on, SUM({name} = 0) AS {name}_off" for name in flags
    )
    report(
        f"{entity}_flag_mix_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} flag mix by status",
        (
            f"SELECT status, COUNT(*) AS records{columns} FROM {entity} "
            "GROUP BY status ORDER BY status"
        ),
    )


def _date_span(spec: EntitySpec) -> None:
    entity = spec.name
    dated = next((f.name for f in spec.fields if f.kind in ("date", "stamp")), None)
    if dated is None:
        return
    report(
        f"{entity}_date_span_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} {dated.replace('_', ' ')} span against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            f"MIN(date({dated})) AS earliest, MAX(date({dated})) AS latest, "
            f"COUNT(DISTINCT date({dated})) AS distinct_days, "
            f"COALESCE(SUM(date({dated}) < date(:as_of)),0) AS before_as_of, "
            f"COALESCE(SUM(date({dated}) >= date(:as_of)),0) AS from_as_of "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("before_as_of", 0),
    )


def _numeric_bands(spec: EntitySpec) -> None:
    entity = spec.name
    numeric = next((f.name for f in spec.fields if f.kind in ("int", "money")), None)
    if numeric is None:
        return
    report(
        f"{entity}_numeric_bands_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} {numeric.replace('_', ' ')} bands by status",
        (
            "SELECT status, COUNT(*) AS records, "
            f"COALESCE(SUM({numeric} IS NULL OR {numeric} = 0),0) AS zero_band, "
            f"COALESCE(SUM({numeric} BETWEEN 1 AND 99),0) AS small_band, "
            f"COALESCE(SUM({numeric} BETWEEN 100 AND 999),0) AS medium_band, "
            f"COALESCE(SUM({numeric} >= 1000),0) AS large_band, "
            f"COALESCE(SUM({numeric}),0) AS total_{numeric}, "
            f"COALESCE(MAX({numeric}),0) AS max_{numeric} "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _status_age(spec: EntitySpec) -> None:
    entity = spec.name
    age = "(unixepoch(:as_of) - unixepoch(created_at)) / 86400"
    report(
        f"{entity}_status_age_profile2",
        spec.group,
        f"{entity.replace('_', ' ')} record age by status against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            f"COALESCE(SUM({age}),0) * 10 / COUNT(*) AS avg_age_days_x10, "
            f"COALESCE(MAX({age}),0) AS oldest_age_days, "
            f"COALESCE(MIN({age}),0) AS newest_age_days, "
            "MIN(created_at) AS first_created, MAX(created_at) AS last_created "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def declare_profile2(*entities: str) -> None:
    """Declare the six second-profile shapes for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        _lifecycle(spec)
        _text_span(spec)
        _flag_mix(spec)
        _date_span(spec)
        _numeric_bands(spec)
        _status_age(spec)
