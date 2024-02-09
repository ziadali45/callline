# Security

## Actor attribution, not authentication

Every mutation requires a non-blank `--actor` and is written to the
audit log. This is **attribution**: Callline is a single-operator local
tool and does not authenticate the actor string. Anyone with shell and
database access can write as any actor. Protect the database file with
filesystem permissions; it is created `0600`, as are backups and exports.

## Data protection

- The database, WAL sidecars, backups, and exports are `0600`.
- Recording retention and legal-hold rules are enforced in validators:
  a recording on legal hold cannot be deleted.
- Consent records, data requests, and breach incidents are first-class
  entities so compliance work is auditable.
- Secrets come from the environment only (`CALLLINE_SENTRY_DSN`).
  No credentials are stored in the database or the repository.

## SQL discipline

Values are always bound parameters. Identifiers (table and column
names) come only from entity declarations, which are validated against
a closed pattern at declaration time. `LIKE` wildcards in search input
are escaped.
