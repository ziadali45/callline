# Changelog

## [1.0.1] - 2026-04-11

- Runbook examples execute in the docs test suite, including the
  initialisation step the import example needs.
- Move-action helpers are imported from their home module; the
  bottom-of-file re-exports in the action engine are gone.
- The CLI entity sweep asserts exact code, initial status, and label.

## [1.0.0] - 2026-03-14

- Group audit, assurance, control, and dependent declarations derive
  from the registry and the declared reference graph instead of
  restating entity lists per shape and group.
- Audit listing limit is bounded with a typed refusal; stale lint
  ignores dropped where the code verifies clean without them.
- Literal scenario tables extend to variant3 and variant4 levels for
  assurance and control reports, with report names and columns
  derived from entity specs in the shared harness.
- Export/import profile scenario tables cover all twelve groups.
- Catalogue declares 2689 reports and 496 actions (3627 leaves).

## [0.9.0] - 2025-12-27

- Literal scenario tables use a compact case shape with omitted
  defaults, and a third seeded scenario level covers assurance and
  control reports on larger datasets across the groups.
- Assurance variant tables now cover all twelve groups, control
  variant tables cover all twelve groups, and variant2 tables cover
  assurance for all groups and control for six groups.
- Profile scenario entity lists derive from the registry instead of
  restating group membership in every test module.
- Catalogue still declares 2689 reports and 496 actions (3627 leaves).

## [0.8.0] - 2025-10-29

- Assurance reports across all twelve groups: code integrity, field
  coverage, reference integrity, and timestamp integrity declared from
  entity specs, with attestation actions and literal exact scenario
  tables for every group.
- Control reports across all twelve groups: choice mix, numeric span,
  date window, label duplicates, reference status mix, and dwell bands,
  with note-clearing actions and literal exact scenario tables.
- Audit, ageing, trend, and dependent test shapes derive from shared
  harness helpers instead of per-group copies.
- Catalogue now declares 2689 reports and 496 actions (3627 leaves).

## [0.7.0] - 2025-09-06

- Cross-entity review reports across all twelve groups: exposure,
  reconciliation, coverage, backlog, funnel, retention, and earnings
  views with exact seeded figures, plus a second review family and
  variant scenarios asserting the same reports on larger datasets.
- Guarded review actions for settled-contract closure, credit
  suspension, queue retirement, agent exit, overtime approval,
  ticket closure, QA finalisation, campaign completion, trunk
  decommission, plan execution, breach closure, workstation
  retirement, timesheet approval, and bonus payment.
- Profile scenario, CLI, export, and pinned-instant test shapes
  derive from shared harness helpers instead of per-group copies.
- Catalogue now declares 1969 reports and 352 actions (2763 leaves).

## [0.6.0] - 2025-06-14

- Derived profile reports across all twelve groups: completeness,
  freshness, weekday, code-span, notes, and reference coverage, plus
  lifecycle, text-span, flag-mix, date-span, numeric-band, and
  status-age profiles declared from entity specs in two builders.
- Dependent and parent-context rollups derive from the reference
  graph in one builder; child aliases qualify by field when a record
  references the same parent twice, so totals cannot overwrite.
- Audit test shapes and catalogue module lists derive from specs and
  imports instead of restated per-group lists.
- Catalogue now declares 1801 reports and 328 actions (2571 leaves).

## [0.5.1] - 2025-04-19

- Dependent rollups use correlated subqueries per child instead of
  multi-child joins, so totals cannot fan out.

## [0.5.0] - 2025-04-05

- Audit depth across all twelve groups: status ledgers, dimension
  breakdowns, numeric profiles, date horizons, reference targets,
  ageing bands, monthly trends, dependent and parent-context rollups,
  and guarded lifecycle moves declared as data.
- Audit report shapes derive from entity specs in one builder instead
  of copied per-group SQL; report parameter kinds are declared in one
  table rather than inferred from parameter names.
- Catalogue now declares 997 reports and 328 actions (1767 leaves).

## [0.4.0] - 2025-01-14

- Insight and depth reports and guarded actions across all twelve
  groups; duplicate thin reports and unguarded duplicate actions
  retired into guarded keepers.
- Catalogue now declares 489 reports and 199 actions (1130 leaves).
- Coverage floor enforced in CI; restore replaces beside the live
  database before reopening the caller handle.

## [0.3.1] - 2024-09-11

- Restore queue seeds in exact report tests; coverage floor 92.

## [0.3.0] - 2024-08-24

- Desk depth for billing, estate, finance, queues, people,
  interactions, and clients: exact-figure reports and guarded
  actions with stable refusal codes.
- Duplicate handle-time, outcome-mix, resolution, priority,
  escalation, and survey reports retired into richer keepers.
- Numeric report parameters coerced before binding; bad dates in
  actions refuse with a stable code instead of a traceback.

## [0.2.0] - 2024-04-23

- Second-order desk reports and guarded actions for interactions,
  scheduling, quality, campaigns, telephony, workforce, and
  compliance (ageing bands, breach risk,
  overlap and exhaustion guards), with exact-figure scenario tests.
- Catalogue now declares 243 reports and 69 actions (754 leaves).
- Typed boundary errors: status in update values refused, database
  permission and sqlite failures surface as typed environment errors.

## [0.1.0] - 2024-01-25

- Contact centre operations CLI: 72 entities across clients, queues,
  people, scheduling, interactions, quality, campaigns, telephony,
  workforce, compliance, facilities, and finance.
- Declaration-driven records with lifecycles, cross-entity validators,
  audited mutations, and sequence codes.
- 116 declared reports with alert shaping and 36 transactional actions.
- Export/import with reference remapping, verified backup/restore,
  health and Prometheus metrics, structured JSON logging.
