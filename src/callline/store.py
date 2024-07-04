"""SQLite store: WAL, 0600 from creation, frozen migrations, audit.

One transaction boundary per multi-row write: ``write()`` opens
``BEGIN IMMEDIATE`` and nested calls join the outer transaction, so
check-then-write rules re-read inside the lock.
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from importlib import resources
from pathlib import Path

from callline import clock
from callline.errors import environment, validation

SCHEMA_VERSION = 1
MIGRATIONS = ("0001_initial.sql",)


def _migration_sql(name: str) -> str:
    return resources.files("callline.schema").joinpath(name).read_text(encoding="utf-8")


class Store:
    def __init__(self, path: Path, conn: sqlite3.Connection) -> None:
        self.path = path
        self.conn = conn
        self._depth = 0

    @classmethod
    def open(cls, path: str | Path, *, create: bool = True) -> Store:
        db_path = Path(path)
        if db_path.parent and not db_path.parent.exists():
            raise environment(
                "db_unwritable", f"database directory {db_path.parent} does not exist"
            )
        if not create and not db_path.exists():
            raise environment("db_missing", f"database {db_path} does not exist; run init first")
        try:
            conn = sqlite3.connect(db_path, isolation_level=None)
        except (sqlite3.Error, OSError) as exc:
            raise environment("db_unwritable", f"cannot open database {db_path}: {exc}") from exc
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA busy_timeout=5000")
            store = cls(db_path, conn)
            store._migrate()
        except (sqlite3.Error, OSError) as exc:
            conn.close()
            raise environment("db_corrupt", f"database {db_path} is unusable: {exc}") from exc
        # Tighten on every open: the file may hold customer data and a
        # pre-existing loose-permission database must not stay readable.
        try:
            os.chmod(db_path, 0o600)
            for suffix in ("-wal", "-shm"):
                sidecar = Path(str(db_path) + suffix)
                if sidecar.exists():
                    os.chmod(sidecar, 0o600)
        except OSError as exc:
            store.close()
            raise environment(
                "db_unwritable", f"cannot tighten permissions on {db_path}: {exc}"
            ) from exc
        return store

    def _migrate(self) -> None:
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        row = self.conn.execute("SELECT value FROM schema_meta WHERE key = 'version'").fetchone()
        current = 0
        if row is not None:
            try:
                current = int(row["value"])
            except (TypeError, ValueError):
                raise environment(
                    "schema_unreadable", f"schema version {row['value']!r} is not a number"
                ) from None
        if current > SCHEMA_VERSION:
            raise environment(
                "schema_too_new",
                f"database schema {current} is newer than supported {SCHEMA_VERSION}",
            )
        for index, name in enumerate(MIGRATIONS, start=1):
            if index <= current:
                continue
            with self.write():
                for statement in _statements(_migration_sql(name)):
                    self.conn.execute(statement)
                self.conn.execute(
                    "INSERT OR REPLACE INTO schema_meta(key, value) VALUES ('version', ?)",
                    (str(index),),
                )

    @contextmanager
    def write(self) -> Iterator[None]:
        """One write transaction; nested calls join the outer one."""
        if self._depth:
            self._depth += 1
            try:
                yield
            finally:
                self._depth -= 1
            return
        self.conn.execute("BEGIN IMMEDIATE")
        self._depth = 1
        try:
            yield
        except BaseException:
            self.conn.execute("ROLLBACK")
            raise
        else:
            self.conn.execute("COMMIT")
        finally:
            self._depth = 0

    @contextmanager
    def savepoint(self, name: str) -> Iterator[None]:
        if not name.isidentifier():
            raise validation("bad_savepoint", f"savepoint name {name!r} is not an identifier")
        self.conn.execute(f"SAVEPOINT {name}")
        try:
            yield
        except BaseException:
            self.conn.execute(f"ROLLBACK TO {name}")
            self.conn.execute(f"RELEASE {name}")
            raise
        else:
            self.conn.execute(f"RELEASE {name}")

    def next_code(self, prefix: str) -> str:
        """Sequence codes from a counter row, never COUNT(*) (deletions)."""
        self.conn.execute(
            "INSERT INTO counters(name, value) VALUES (?, 1) "
            "ON CONFLICT(name) DO UPDATE SET value = value + 1",
            (prefix,),
        )
        row = self.conn.execute("SELECT value FROM counters WHERE name = ?", (prefix,)).fetchone()
        return f"{prefix}-{int(row['value']):04d}"

    def audit(
        self, actor: str, action: str, entity: str, record_id: int | None, detail: str = ""
    ) -> None:
        if not actor or not actor.strip():
            raise environment("actor_required", "every mutation needs a non-blank actor")
        self.conn.execute(
            "INSERT INTO audit_log(actor, action, entity, record_id, detail, at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (actor.strip(), action, entity, record_id, detail, clock.stamp()),
        )

    def integrity_ok(self) -> bool:
        row = self.conn.execute("PRAGMA integrity_check").fetchone()
        return bool(row and row[0] == "ok")

    def schema_version(self) -> int:
        row = self.conn.execute("SELECT value FROM schema_meta WHERE key = 'version'").fetchone()
        return int(row["value"]) if row else 0

    def close(self) -> None:
        self.conn.close()


def _statements(sql: str) -> list[str]:
    """Split migration SQL on complete statements, not literal separators."""
    statements: list[str] = []
    buffer = ""
    for line in sql.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            if buffer.strip():
                statements.append(buffer.strip())
            buffer = ""
    if buffer.strip():
        statements.append(buffer.strip())
    return statements
