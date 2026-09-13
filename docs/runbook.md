# Runbook

## Daily operation

```bash
callline --db centre.db init
callline --db centre.db health
callline --db centre.db --actor ops.lead report ticket_overdue_by_priority --as-of 2026-01-15T00:00:00+00:00
callline --db centre.db audit --limit 20
```

Always pass `--actor` for mutations; the audit log records who did what.
Add `--json` for scripting. Exit code `1` means a negative or partial
answer (for example a report with alerts above threshold, or an import
with per-row failures); `2` means the input or environment was unusable.

## Backup and restore

```bash
callline --db centre.db backup centre-backup.db
callline --db centre.db restore centre-backup.db
```

Backups are staged beside the destination and replaced atomically with
`0600` permissions. Restore verifies integrity and schema version before
swapping and leaves the store usable afterwards.

## Export and import

```bash
callline --db centre.db export centre.json
callline --db other.db init
callline --db other.db import centre.json
```

Import remaps references by record code, validates every row at its
imported status, and reports per-row failures without aborting the file.

## Metrics and logging

`callline --db centre.db metrics` prints Prometheus gauges derived from
live table counts. Log lines are JSON via structlog. Set
`CALLLINE_SENTRY_DSN` to enable Sentry error reporting; without it, no
telemetry leaves the machine.

## Health checks

`callline --db centre.db health` exits non-zero when integrity checks
fail, which makes it suitable as a container `HEALTHCHECK`.

## Audit retention

The audit log is append-only inside the database. Export it with the
database backup on the same schedule, keep backups mode 0600, and
retain them for at least the longest recording-retention policy in
force. Restore drills should verify the audit tail matches the
backup manifest before the restored database accepts mutations.
