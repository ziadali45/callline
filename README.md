# Callline

Contact centre operations from the command line: queues and skills, agents
and teams, shifts and rosters, calls and tickets, quality scoring,
outbound campaigns, telephony assets, workforce forecasting, compliance,
facilities, and the money that ties client contracts to invoices.

Callline keeps one SQLite database per operation. Every mutation is
audited with the acting operator, every record carries a stable sequence
code, and every report is a declared query over live data — no cached
totals to drift.

## Quick start

```bash
callline --db centre.db init
callline --db centre.db --actor ops.lead client add --name "Northwind Retail"
callline --db centre.db client list
callline --db centre.db health
```

Add `--json` to any command for machine-readable output. Exit codes are
consistent everywhere: `0` answered, `1` negative or partial answer,
`2` unusable input or environment.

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

## Documentation

- `docs/runbook.md` — day-to-day operation, backup and restore.
- `docs/architecture.md` — layering, storage, and invariants.
- `SECURITY.md` — actor attribution model and data protection.
- `CONTRIBUTING.md` — development setup and quality gates.
