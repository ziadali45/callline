"""Profile report declarations derived from entity specs.

One home for the profile shapes every group shares: optional-field
completeness, update freshness, creation weekday, code span, notes
coverage, and reference linkage. SQL is built from declared fields
with bound parameters only, so a new entity gains its profile reports
by naming it here instead of copying SQL.
"""

from __future__ import annotations

from callline.registry import ENTITIES
from callline.reports_audit import _numeric_totals
from callline.reports_engine import report
from callline.specs import EntitySpec


def _completeness(spec: EntitySpec) -> None:
    entity = spec.name
    optional = [field.name for field in spec.fields if not field.required]
    filled = "".join(
        f", SUM({name} IS NOT NULL AND {name} <> '') AS filled_{name}"
        f", SUM({name} IS NULL OR {name} = '') AS missing_{name}"
        for name in optional
    )
    report(
        f"{entity}_completeness_profile",
        spec.group,
        f"{entity.replace('_', ' ')} optional-field completeness by status",
        (
            "SELECT status, COUNT(*) AS records, "
            "SUM(notes <> '') AS with_notes, SUM(notes = '') AS without_notes"
            f"{filled} FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _freshness(spec: EntitySpec) -> None:
    entity = spec.name
    age = "(unixepoch(:as_of) - unixepoch(updated_at)) / 86400"
    report(
        f"{entity}_freshness_profile",
        spec.group,
        f"{entity.replace('_', ' ')} update freshness bands against as-of",
        (
            "SELECT status, COUNT(*) AS records, "
            f"SUM({age} <= 0) AS today, SUM({age} BETWEEN 1 AND 7) AS within_week, "
            f"SUM({age} BETWEEN 8 AND 30) AS within_month, "
            f"SUM({age} BETWEEN 31 AND 90) AS within_quarter, "
            f"SUM({age} > 90) AS stale, MIN(updated_at) AS oldest_update, "
            f"MAX(updated_at) AS newest_update FROM {entity} "
            "GROUP BY status ORDER BY status"
        ),
        alert=("stale", 0),
    )


def _weekday(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_weekday_profile",
        spec.group,
        f"{entity.replace('_', ' ')} creation weekday rhythm by status",
        (
            "SELECT CAST(strftime('%w', created_at) AS INTEGER) AS weekday, "
            "status, COUNT(*) AS records, COUNT(*) * 10000 / "
            f"MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp"
            f"{_numeric_totals(spec)} FROM {entity} "
            "GROUP BY weekday, status ORDER BY weekday, status"
        ),
    )


def _code_span(spec: EntitySpec) -> None:
    entity = spec.name
    suffix = "CAST(substr(code, instr(code, '-') + 1) AS INTEGER)"
    report(
        f"{entity}_code_span_profile",
        spec.group,
        f"{entity.replace('_', ' ')} code prefix span and gaps by status",
        (
            "SELECT substr(code, 1, instr(code, '-') - 1) AS prefix, status, "
            f"COUNT(*) AS records, MIN({suffix}) AS first_number, "
            f"MAX({suffix}) AS last_number, "
            f"MAX({suffix}) - MIN({suffix}) + 1 - COUNT(*) AS gaps, "
            f"COALESCE(SUM({suffix}),0) * 10 / COUNT(*) AS avg_number_x10 "
            f"FROM {entity} GROUP BY prefix, status ORDER BY prefix, status"
        ),
    )


def _notes(spec: EntitySpec) -> None:
    entity = spec.name
    report(
        f"{entity}_notes_profile",
        spec.group,
        f"{entity.replace('_', ' ')} notes coverage and length bands by status",
        (
            "SELECT status, COUNT(*) AS records, SUM(notes = '') AS empty_notes, "
            "SUM(length(notes) BETWEEN 1 AND 40) AS short_notes, "
            "SUM(length(notes) BETWEEN 41 AND 160) AS medium_notes, "
            "SUM(length(notes) > 160) AS long_notes, "
            "COALESCE(SUM(length(notes)),0) AS note_chars, "
            "COALESCE(MAX(length(notes)),0) AS longest_note "
            f"FROM {entity} GROUP BY status ORDER BY status"
        ),
    )


def _ref_coverage(spec: EntitySpec) -> None:
    entity = spec.name
    refs = spec.ref_fields()
    if not refs:
        return
    columns = "".join(
        f", SUM({field.name} IS NOT NULL) AS linked_{field.name}"
        f", COUNT(DISTINCT {field.name}) AS targets_{field.name}"
        for field in refs
    )
    report(
        f"{entity}_ref_coverage_profile",
        spec.group,
        f"{entity.replace('_', ' ')} reference linkage coverage by status",
        (
            f"SELECT status, COUNT(*) AS records{columns} FROM {entity} "
            "GROUP BY status ORDER BY status"
        ),
    )


def declare_profile(*entities: str) -> None:
    """Declare the six profile shapes for each named entity."""
    for name in entities:
        spec = ENTITIES[name]
        _completeness(spec)
        _freshness(spec)
        _weekday(spec)
        _code_span(spec)
        _notes(spec)
        _ref_coverage(spec)
