"""Assurance report declarations derived from entity specs.

One home for the integrity shapes every group shares: code uniqueness,
field coverage, reference linkage, and timestamp ordering. SQL is
built from declared fields with bound parameters only, so a new
entity gains its assurance reports by naming it in its group module.
"""

from __future__ import annotations

from callline.registry import ENTITIES, group_entities
from callline.reports_engine import report
from callline.specs import EntitySpec


def _code_integrity(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_code_integrity_assurance",
        spec.group,
        f"{entity.replace('_', ' ')} code integrity by status",
        (
            "SELECT status, COUNT(*) AS records, COUNT(DISTINCT code) AS distinct_codes, "
            "COUNT(*) - COUNT(DISTINCT code) AS duplicate_codes, MIN(code) AS first_code, "
            "MAX(code) AS last_code, SUM(notes = '') AS empty_notes, "
            f"SUM(notes <> '') AS noted FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("duplicate_codes", 0),
    )


def _field_coverage(spec: EntitySpec) -> None:
    entity = spec.name
    filled = "".join(
        f", SUM({field.name} IS NOT NULL AND {field.name} <> '') AS filled_{field.name}"
        if field.kind == "text"
        else f", SUM({field.name} IS NOT NULL) AS filled_{field.name}"
        for field in spec.fields
    )
    report(
        f"{entity}_field_coverage_assurance",
        spec.group,
        f"{entity.replace('_', ' ')} field coverage by status",
        f"SELECT status, COUNT(*) AS records{filled} FROM {entity} GROUP BY status ORDER BY status",
    )


def _ref_integrity(spec: EntitySpec) -> None:
    entity = spec.name
    columns = "".join(
        f", SUM({field.name} IS NOT NULL) AS linked_{field.name}"
        f", SUM({field.name} IS NULL) AS unlinked_{field.name}"
        f", COUNT(DISTINCT {field.name}) AS targets_{field.name}"
        for field in spec.ref_fields()
    )
    report(
        f"{entity}_ref_integrity_assurance",
        spec.group,
        f"{entity.replace('_', ' ')} reference linkage by status",
        (
            f"SELECT status, COUNT(*) AS records, {len(spec.ref_fields())} AS refs_declared"
            f"{columns} FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _timestamp_integrity(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_timestamp_integrity_assurance",
        spec.group,
        f"{entity.replace('_', ' ')} timestamp ordering against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            "SUM(date(created_at) > date(:as_of)) AS created_after_as_of, "
            "SUM(updated_at < created_at) AS updated_before_created, "
            "SUM(date(updated_at) = date(created_at)) AS same_day_updates, "
            "COALESCE(SUM((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            "AS dwell_hours_total, "
            "COALESCE(MAX((unixepoch(updated_at) - unixepoch(created_at)) / 3600),0) "
            "AS dwell_hours_max, MIN(created_at) AS first_created, "
            f"MAX(updated_at) AS last_updated FROM {entity} GROUP BY status ORDER BY status"
        ),
        alert=("updated_before_created", 0),
    )


def declare_assurance_reports(*entities: str) -> None:
    """Declare the four assurance shapes for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        _code_integrity(spec)
        _field_coverage(spec)
        _ref_integrity(spec)
        _timestamp_integrity(spec)


def declare_group_assurance(group: str) -> None:
    """Declare the four assurance shapes for every entity in one group."""
    declare_assurance_reports(*group_entities(group))
