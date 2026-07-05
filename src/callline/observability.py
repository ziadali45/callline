"""Structured logging, error tracking, and DB-derived metrics.

Real libraries, genuinely wired: structlog renders JSON log lines,
sentry-sdk initialises only when ``CALLLINE_SENTRY_DSN`` is set, and
prometheus-client gauges are computed from live table counts.
"""

from __future__ import annotations

import os
import sys
from typing import Any, cast

import sentry_sdk
import structlog
from prometheus_client import CollectorRegistry, Gauge, generate_latest

from callline.registry import ENTITIES
from callline.store import Store

_configured = False


class _StderrLogger:
    """structlog sink resolving stderr at write time (test capture safe)."""

    def msg(self, message: str) -> None:
        print(message, file=sys.stderr)

    debug = info = warning = error = critical = msg


def configure_logging() -> structlog.stdlib.BoundLogger:
    global _configured
    if not _configured:
        structlog.configure(
            processors=[
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso", utc=True),
                structlog.processors.JSONRenderer(),
            ],
            # Logs go to stderr so stdout stays machine-readable.
            logger_factory=lambda *args: _StderrLogger(),
        )
        dsn = os.environ.get("CALLLINE_SENTRY_DSN")
        if dsn:
            sentry_sdk.init(dsn=dsn, traces_sample_rate=0.0)
        _configured = True
    return cast("structlog.stdlib.BoundLogger", structlog.get_logger("callline"))


def log_error(code: str, message: str) -> None:
    """Emit one structured error line; Sentry captures when configured."""
    configure_logging().warning("command_failed", code=code, message=message)
    if os.environ.get("CALLLINE_SENTRY_DSN"):
        sentry_sdk.capture_message(f"{code}: {message}", level="warning")


def _entity_counts(store: Store) -> dict[str, int]:
    """Record counts for every entity in one UNION ALL query."""
    parts = []
    names: list[str] = []
    for name, spec in ENTITIES.items():
        parts.append(f"SELECT ? AS entity, COUNT(*) AS n FROM {spec.table}")
        names.append(name)
    rows = store.conn.execute(" UNION ALL ".join(parts), names).fetchall()
    return {str(row["entity"]): int(row["n"]) for row in rows}


def health(store: Store) -> dict[str, Any]:
    counts = _entity_counts(store)
    return {
        "status": "ok" if store.integrity_ok() else "degraded",
        "schema_version": store.schema_version(),
        "entities": len(ENTITIES),
        "records": sum(counts.values()),
        "counts": counts,
    }


def metrics_text(store: Store) -> str:
    registry = CollectorRegistry()
    records = Gauge("callline_records", "Records per entity", ["entity"], registry=registry)
    for name, count in _entity_counts(store).items():
        records.labels(entity=name).set(count)
    audit = Gauge("callline_audit_events", "Audit log events", registry=registry)
    row = store.conn.execute("SELECT COUNT(*) AS n FROM audit_log").fetchone()
    audit.set(int(row["n"]))
    return generate_latest(registry).decode("utf-8")
