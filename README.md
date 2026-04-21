# Callline

Contact centre operations from the command line: queues and skills, agents
and teams, shifts and rosters, calls and tickets, quality scoring,
outbound campaigns, telephony assets, workforce forecasting, compliance,
facilities, and the money that ties client contracts to invoices.

Callline keeps one SQLite database per operation. Every mutation is
audited with the acting operator, every record carries a stable sequence
code, and every report is a declared query over live data — no cached
totals to drift. The catalogue declares 72 entities, 2689 reports,
496 actions, and 3627 CLI leaves.

## Installation

Callline needs Python 3.10 or newer. From a checkout, install the
locked environment and run the console script through uv:

```bash
pip install -e .
uv run callline --help
```

The container image builds the same locked environment; the compose
file runs the health leaf against a named volume:

```bash
docker compose up --build
```

## Quick start

```bash
callline --db centre.db init
callline --db centre.db --actor ops.lead client add --name "Northwind Retail" \
  --industry retail --contact-name "Jo North" --contact-email jo@example.com \
  --country GB --credit-limit 5000.00 --account-manager ops.lead
callline --db centre.db client list
callline --db centre.db health
```

Add `--json` to any command for machine-readable output. Exit codes are
consistent everywhere: `0` answered, `1` negative or partial answer,
`2` unusable input or environment.

## Configuration

There is no config file: the database path (`--db`), the acting
operator (`--actor`, required for every mutation), and `--json` are
passed per command, so one host can serve several operations side by
side. `CALLLINE_SENTRY_DSN` optionally enables error reporting; see
`.env.example`. Structured JSON log lines go to stderr, keeping
stdout machine-readable.

## Areas

- **Clients** — contracts, rate cards, invoices, credit notes.
- **Queues** — skills, routing, SLA policies, dispositions.
- **People** — agents, teams, skills, shift patterns, rosters.
- **Scheduling** — shifts, swaps, absence, leave, overtime, holidays.
- **Interactions** — calls, callbacks, tickets, escalations, surveys.
- **Quality** — QA criteria and evaluations, coaching, training, reviews.
- **Campaigns** — outbound lists, leads, scripts, knowledge articles.
- **Telephony** — trunks, extensions, IVR flows, recordings, retention.
- **Workforce** — forecasts, staffing plans, adherence, service snapshots.
- **Compliance** — checks, findings, data requests, breaches, complaints.
- **Facilities** — sites, workstations, headsets, licences, vendors.
- **Finance** — budgets, expenses, payroll, timesheets, bonuses, referrals.

## Desk depth

Beyond the base catalogue, each operational desk declares its own
exact-figure reports and guarded actions over the same records:

- **Service desk** — ticket ageing, breach risk, escalation load, and
  guarded assignment, resolution, and reopen actions.
- **Roster desk** — queue-day coverage gaps, missed-shift and overtime
  concentration, leave overlap risk, and roster publication guards.
- **Quality desk** — QA score bands, calibration drift, coaching
  completion, training backlog, and evaluation finalisation guards.
- **Campaign desk** — lead ageing and exhaustion, conversion yield by
  list and source, cost per conversion, and do-not-call guards.
- **Telephony desk** — trunk headroom, extension assignment, IVR
  flow coverage, recording retention, and licence expiry guards.
- **Workforce desk** — forecast accuracy, staffing gaps, adherence
  patterns, shrinkage, and forecast publication guards.
- **Compliance desk** — finding ageing bands, data-request windows,
  breach notification risk, consent coverage, and complaint uphold
  rates, with escalation and erasure guards.
- **Billing desk** — credit utilisation, ageing bands, overdue
  concentration, contract seat coverage, and guarded void, partial
  credit, suspension, renewal, and rate-card supersession actions.

Desk reports use integer basis points and whole-day ages from a
caller-supplied `--as-of` date, so every figure is exact and
reproducible. Desk actions refuse with stable error codes before any
write when their guards fail, and a refusal changes nothing.

## Documentation

- `docs/runbook.md` — day-to-day operation, backup and restore.
- `docs/architecture.md` — layering, storage, and invariants.
- `SECURITY.md` — actor attribution model and data protection.
- `CONTRIBUTING.md` — development setup and quality gates.

## Working with records

Every entity supports the same leaves: `add`, `list`, `show`, `update`,
`transition`, and `delete`. References accept a record code or numeric
id. Money flags take decimal dollars and are stored as integer cents;
fractional cents are refused rather than rounded.

```bash
callline --db centre.db --actor ops.lead agent add --name "Mina Ops" \
  --email mina@example.com --employee-no E-100 --hired-on 2026-01-05 \
  --languages en,ar --employment full_time
callline --db centre.db agent list --status applicant --limit 20
callline --db centre.db --actor ops.lead agent transition AGT-0001 training
```

## Reports and actions

Declared reports answer operational questions over live data; an alert
column above its threshold makes the answer partial (exit `1`) instead
of silently succeeding. Actions are transactional multi-record
operations: issuing an invoice checks its lines sum to the subtotal,
paying one checks the amount due after applied credit notes, approving
a shift swap reassigns the shift, and publishing a roster moves every
draft entry for a date in one transaction.

```bash
callline --db centre.db report invoices_outstanding
callline --db centre.db report billing_ageing_band_shares --as-of 2026-06-01
callline --db centre.db --actor finance.lead action issue-invoice --invoice INV-0001
```

## Profile reports

Every entity carries derived profile reports: completeness and notes
coverage, freshness against an `--as-of` date with a stale alert,
weekday mix, code and text spans, reference coverage, lifecycle and
status age, flag mix, date spans with a before-as-of alert, and
numeric bands. They are declared from entity specs, so a new field
appears in the profiles without new report code.

```bash
callline --db centre.db report agent_completeness_profile
callline --db centre.db report agent_freshness_profile --as-of 2026-06-01
callline --db centre.db report invoice_numeric_bands_profile2
```

## Workforce analysis

`analyse` runs the Erlang C staffing model for an interval: contacts,
average handle time, service-level target, and shrinkage produce the
agents required, expected service level, occupancy, and abandonment
estimate. Invalid inputs fail with a typed error, never a silent clamp.

```bash
callline analyse --contacts 900 --aht 240 --target-pct 80 --target-seconds 20
```

## Data safety

The database, WAL sidecars, backups, and exports are created `0600`.
Backups are staged beside the destination and replaced atomically;
restore verifies integrity and schema version before swapping. Export
and import remap references by record code and report per-row failures
without aborting the file. Every mutation is audited with the acting
operator; see `SECURITY.md` for the attribution model.

## Operations

`health` checks integrity and is wired as the container healthcheck.
`metrics` prints Prometheus gauges derived from live table counts, log
lines are structured JSON, and Sentry reporting is enabled only when
`CALLLINE_SENTRY_DSN` is set. See `docs/runbook.md` for daily
operation and `docs/architecture.md` for the layering invariants.

## Development

```bash
pip install -e .
ruff format --check src tests tools
ruff check src tests tools
mypy src
pytest
uv run python tools/duplication.py
```

The test suite exercises the real entry point: lifecycle walks and
refusals for every entity, exact-figure report scenarios, action
transactions with rollback, transfer round-trips, and the examples in
this README. See `CONTRIBUTING.md` for the full gate list.

## Exit codes

Every command follows one contract, in text and `--json` modes alike:

- `0` — the command answered completely.
- `1` — a negative or partial answer: a report alert fired, or an
  import applied with per-row failures that are listed in the output.
- `2` — unusable input or environment: unknown fields, missing
  references, invalid transitions, fractional cents, or an unwritable
  database path. The error carries a stable machine-readable code.

Refusals are typed and loud. Nothing is silently clamped, rounded,
defaulted, or skipped, so scripts can branch on the exit code and the
error code without parsing prose.
