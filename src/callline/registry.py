"""The entity registry: every declaration, checked as a whole."""

from __future__ import annotations

from callline import (
    entities_campaigns,
    entities_clients,
    entities_compliance,
    entities_facilities,
    entities_finance,
    entities_interactions,
    entities_people,
    entities_quality,
    entities_queues,
    entities_scheduling,
    entities_telephony,
    entities_workforce,
)
from callline.errors import validation
from callline.specs import EntitySpec

_MODULES = (
    entities_clients,
    entities_queues,
    entities_people,
    entities_scheduling,
    entities_interactions,
    entities_quality,
    entities_campaigns,
    entities_telephony,
    entities_workforce,
    entities_compliance,
    entities_facilities,
    entities_finance,
)

ENTITIES: dict[str, EntitySpec] = {}
for _module in _MODULES:
    for _spec in _module.ENTITIES:
        if _spec.name in ENTITIES:
            raise ValueError(f"duplicate entity {_spec.name}")
        ENTITIES[_spec.name] = _spec

# Cross-checks that only make sense with the whole catalogue in view:
# reference targets exist, prefixes are unique, label fields are real.
_prefixes: dict[str, str] = {}
for _spec in ENTITIES.values():
    if _spec.prefix in _prefixes:
        raise ValueError(
            f"prefix {_spec.prefix} used by {_prefixes[_spec.prefix]} and {_spec.name}"
        )
    _prefixes[_spec.prefix] = _spec.name
    if _spec.field_named(_spec.label_field) is None:
        raise ValueError(f"{_spec.name} label field {_spec.label_field} is not declared")
    for _field in _spec.ref_fields():
        if _field.ref not in ENTITIES:
            raise ValueError(f"{_spec.name}.{_field.name} references unknown {_field.ref}")
    for _status, _targets in _spec.transitions.items():
        for _target in _targets:
            if _target not in _spec.transitions:
                raise ValueError(f"{_spec.name}.{_status} targets undeclared {_target}")
    for _unique in _spec.unique:
        for _column in _unique:
            if _spec.field_named(_column) is None:
                raise ValueError(f"{_spec.name} unique column {_column} is not declared")


def group_entities(group: str) -> tuple[str, ...]:
    """Entity names declared for one group, in registry order."""
    return tuple(spec.name for spec in ENTITIES.values() if spec.group == group)


def spec_or_fail(name: str) -> EntitySpec:
    spec = ENTITIES.get(name)
    if spec is None:
        raise validation("unknown_entity", f"unknown entity {name!r}")
    return spec
