"""Dependent and parent-context reports derived from the ref graph.

One home for both shapes: a dependents ledger counts every child
record pointing at a parent, per child entity and reference field so
aliases never collide, and a parent-context ledger groups records by
their first reference target. Open means not in a terminal status.
"""

from __future__ import annotations

from callline.registry import ENTITIES, group_entities
from callline.reports_audit import _numeric_totals
from callline.reports_engine import report
from callline.specs import EntitySpec


def _terminal(spec: EntitySpec) -> str:
    closed = [status for status, targets in spec.transitions.items() if not targets]
    return ", ".join(f"'{status}'" for status in closed) or "''"


def _dependents(spec: EntitySpec) -> None:
    entity = spec.name
    columns = ""
    for child in ENTITIES.values():
        pointing = [field for field in child.ref_fields() if field.ref == entity]
        for field in pointing:
            alias = child.name if len(pointing) == 1 else f"{child.name}_{field.name}"
            columns += (
                f", (SELECT COUNT(*) FROM {child.name} WHERE {field.name} = t.id)"
                f" AS {alias}_records"
                f", (SELECT COUNT(*) FROM {child.name} WHERE {field.name} = t.id"
                f" AND status NOT IN ({_terminal(child)})) AS {alias}_open"
            )
            for numeric in child.fields:
                if numeric.kind in ("int", "money"):
                    columns += (
                        f", (SELECT COALESCE(SUM({numeric.name}),0) FROM {child.name}"
                        f" WHERE {field.name} = t.id) AS {alias}_{numeric.name}_total"
                    )
    report(
        f"{entity}_dependents_audit",
        spec.group,
        f"{entity.replace('_', ' ')} dependent records by parent status",
        (
            f"SELECT t.status AS status, COUNT(*) AS records{columns} "
            f"FROM {entity} t GROUP BY t.status ORDER BY t.status"
        ),
    )


def _parent_context(spec: EntitySpec) -> None:
    entity = spec.name
    refs = spec.ref_fields()
    if not refs:
        return
    field = refs[0]
    parent = ENTITIES[field.ref or ""]
    report(
        f"{entity}_parent_context_audit",
        spec.group,
        f"{entity.replace('_', ' ')} records in {parent.name.replace('_', ' ')} context",
        (
            f"SELECT p.code AS {field.name}_code, p.status AS {field.name}_status, "
            "t.status AS status, COUNT(*) AS records, COUNT(*) * 10000 / "
            f"MAX((SELECT COUNT(*) FROM {entity}),1) AS share_bp"
            f"{_numeric_totals(spec).replace('SUM(', 'SUM(t.').replace('MAX(', 'MAX(t.')} "
            f"FROM {entity} t LEFT JOIN {parent.name} p ON p.id = t.{field.name} "
            f"GROUP BY p.code, p.status, t.status "
            "ORDER BY records DESC, p.code, t.status"
        ),
    )


def declare_dependents(*entities: str) -> None:
    """Declare dependents ledgers for each named entity."""
    for name in entities:
        _dependents(ENTITIES[name])


def declare_parent_context(*entities: str) -> None:
    """Declare parent-context ledgers for each named entity."""
    for name in entities:
        _parent_context(ENTITIES[name])


def declare_group_dependents(group: str) -> None:
    """Declare dependents and parent-context ledgers for one group.

    Dependents ledgers cover entities other records point at;
    parent-context ledgers cover entities with reference fields.
    Both sets derive from the declared reference graph.
    """
    targets = {f.ref for spec in ENTITIES.values() for f in spec.ref_fields()}
    entities = group_entities(group)
    declare_dependents(*(name for name in entities if name in targets))
    declare_parent_context(
        *(name for name in entities if ENTITIES[name].ref_fields())
    )
