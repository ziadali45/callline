# Architecture

Callline is declaration-driven. Each entity is declared once as an
`EntitySpec` (fields, lifecycle, validators, uniqueness); the SQLite
schema, CLI surface, validation, and transfer format derive from that
single declaration.

## Layers

1. **Declarations** (`entities_*.py`, `reports_*.py`, `actions_*.py`) —
   data, not logic. Shorthands (`ref`, `money`, `choice`, `flow`) keep
   declarations compact; derived facts (table name, label, initial
   status) are computed in `specs.py`, never restated.
2. **Store** (`store.py`) — SQLite in WAL mode, `0600` from creation,
   frozen literal migrations, counter-row sequence codes, audit log,
   one `BEGIN IMMEDIATE` transaction boundary per multi-row write.
3. **Domain** (`records.py`, `validators*.py`, `actions_engine.py`) —
   typed validation, cross-entity rules inside the write transaction,
   lifecycle transitions, transactional actions. Action handlers may
   read with bound-parameter SQL through the context tally/record
   helpers; writes go through the domain record functions.
4. **Reports** (`reports_engine.py`) — literal declared SQL with bound
   parameters and alert shaping.
5. **CLI** (`cli.py`) — parse, call, format. Renderers format only.

## Invariants

- Money is integer USD cents; fractional cents are refused.
- SQL values are always bound parameters; identifiers come only from
  entity declarations and closed allowlists.
- Every mutation is audited with a non-blank actor.
- Invalid input fails loudly with a typed error and stable code;
  nothing is silently clamped, defaulted, or skipped.
- One version source of truth (`callline.__version__`).
- The wall clock is read only through `clock.py`.

## Exit codes

`0` answered, `1` negative or partial answer, `2` unusable input or
environment — applied consistently to every handler.
