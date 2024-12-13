"""Entity declarations: one home for every record shape.

An :class:`EntitySpec` declares fields, lifecycle, and validators once;
the store schema, CLI surface, validation, and transfer format all derive
from it. Derived facts (table name, label, initial status, code prefix)
are computed here, never restated at call sites.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from itertools import pairwise

IDENTIFIER = re.compile(r"^[a-z][a-z0-9_]*$")

FIELD_KINDS = ("text", "int", "money", "date", "stamp", "choice", "flag", "ref")


@dataclass(frozen=True)
class Field:
    name: str
    kind: str = "text"
    required: bool = True
    ref: str | None = None
    choices: tuple[str, ...] = ()
    minimum: int | None = None
    maximum: int | None = None
    default: object = None

    def __post_init__(self) -> None:
        if not IDENTIFIER.match(self.name):
            raise ValueError(f"bad field name {self.name!r}")
        if self.kind not in FIELD_KINDS:
            raise ValueError(f"bad field kind {self.kind!r}")
        if self.kind == "ref" and not self.ref:
            raise ValueError(f"ref field {self.name} needs a target entity")
        if self.kind == "choice" and not self.choices:
            raise ValueError(f"choice field {self.name} needs choices")


def text(name: str, *, required: bool = True, default: object = None) -> Field:
    return Field(name, "text", required=required, default=default)


def count(
    name: str,
    *,
    minimum: int = 0,
    maximum: int | None = None,
    required: bool = True,
    default: object = None,
) -> Field:
    return Field(name, "int", required=required, minimum=minimum, maximum=maximum, default=default)


def money(name: str, *, minimum: int = 0, required: bool = True, default: object = None) -> Field:
    return Field(name, "money", required=required, minimum=minimum, default=default)


def pct(name: str, *, required: bool = True, default: object = None) -> Field:
    return Field(name, "int", required=required, minimum=0, maximum=100, default=default)


def date_f(name: str, *, required: bool = True) -> Field:
    return Field(name, "date", required=required)


def stamp_f(name: str, *, required: bool = True) -> Field:
    return Field(name, "stamp", required=required)


def choice(name: str, *choices: str, default: object = None) -> Field:
    return Field(name, "choice", choices=choices, default=default)


def flag(name: str, *, default: bool = False) -> Field:
    return Field(name, "flag", required=False, default=default)


def ref(name: str, target: str, *, required: bool = True) -> Field:
    return Field(name, "ref", required=required, ref=target)


def flow(*statuses: str, **extra: tuple[str, ...]) -> dict[str, tuple[str, ...]]:
    """Linear lifecycle: each status may move to the next; extra adds edges.

    The final status is terminal unless ``extra`` gives it outgoing edges.
    Cancellation is declared explicitly per entity, never assumed.
    """
    transitions: dict[str, tuple[str, ...]] = {}
    for current, nxt in pairwise(statuses):
        transitions[current] = (nxt,)
    transitions[statuses[-1]] = ()
    for status, targets in extra.items():
        transitions[status] = tuple(dict.fromkeys(transitions.get(status, ()) + targets))
        for target in targets:
            transitions.setdefault(target, ())
    return transitions


@dataclass(frozen=True)
class EntitySpec:
    name: str
    group: str
    prefix: str
    fields: tuple[Field, ...]
    transitions: dict[str, tuple[str, ...]]
    validators: tuple[str, ...] = ()
    unique: tuple[tuple[str, ...], ...] = ()
    label_field: str = "name"

    def __post_init__(self) -> None:
        if not IDENTIFIER.match(self.name):
            raise ValueError(f"bad entity name {self.name!r}")
        names = [f.name for f in self.fields]
        if len(names) != len(set(names)):
            raise ValueError(f"duplicate fields in {self.name}")
        for reserved in ("id", "code", "status", "notes", "created_at", "updated_at"):
            if reserved in names:
                raise ValueError(f"{self.name} redeclares reserved field {reserved}")
        if not self.transitions:
            raise ValueError(f"{self.name} needs a lifecycle")

    @property
    def table(self) -> str:
        return self.name

    @property
    def statuses(self) -> tuple[str, ...]:
        return tuple(self.transitions)

    @property
    def initial_status(self) -> str:
        return next(iter(self.transitions))

    @property
    def label(self) -> str:
        return self.name.replace("_", " ")

    def field_named(self, name: str) -> Field | None:
        for item in self.fields:
            if item.name == name:
                return item
        return None

    def ref_fields(self) -> tuple[Field, ...]:
        return tuple(f for f in self.fields if f.kind == "ref")


@dataclass(frozen=True)
class ReportSpec:
    name: str
    group: str
    title: str
    sql: str
    alert_column: str | None = None
    alert_above: float | None = None
    params: tuple[str, ...] = field(default=(), init=False)

    def __post_init__(self) -> None:
        found = tuple(dict.fromkeys(re.findall(r":([a-z][a-z0-9_]*)", self.sql)))
        object.__setattr__(self, "params", found)

    @property
    def label(self) -> str:
        return self.title


@dataclass(frozen=True)
class ActionSpec:
    name: str
    group: str
    title: str
    params: tuple[Field, ...] = ()

    @property
    def handler(self) -> str:
        # The handler is registered under the action name itself; the
        # two were never allowed to differ, so one is derived.
        return self.name

    @property
    def label(self) -> str:
        return self.title
