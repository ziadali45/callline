"""Seed presets and CLI runner shared by every test module.

Seeding goes through the domain creators, never raw inserts, so tests
exercise the same validation operators hit. Preset values satisfy the
cross-entity validators; overrides name only what a test cares about.
"""

from __future__ import annotations

import itertools
import json
from typing import Any

import pytest

from callline import records
from callline.cli import main
from callline.errors import CalllineError
from callline.registry import ENTITIES
from callline.specs import Field
from callline.store import Store

ACTOR = "test.operator"

# Values that keep validators quiet where generic defaults would trip them.
PRESETS: dict[str, dict[str, Any]] = {
    "client_invoice": {"subtotal": 10000, "tax": 2000, "total": 12000},
    "invoice_line": {"quantity": 2, "unit_price": 5000, "amount": 10000},
    "credit_note": {"amount": 1000},
    "team": {"max_size": 10},
    "shift": {"starts_at": "2026-01-15T08:00:00+00:00", "ends_at": "2026-01-15T16:00:00+00:00"},
    "call": {"talk_seconds": 180, "wait_seconds": 20, "wrapup_seconds": 30},
    "ticket": {"opened_at": "2026-01-15T09:00:00+00:00", "due_at": "2026-01-16T09:00:00+00:00"},
    "training_course": {"capacity": 10},
    "staffing_plan": {"required_agents": 5, "planned_agents": 10, "shrinkage_pct": 10},
    "service_snapshot": {"offered": 100, "answered": 90, "abandoned": 10},
    "leave_request": {"starts_on": "2026-02-01", "ends_on": "2026-02-05", "days": 5},
    "overtime_request": {"hours": 2},
    "callback": {"attempts": 0},
    "lead": {"attempts": 0},
    "recording": {"recorded_at": "2026-01-15T10:00:00+00:00", "retention_until": "2027-01-15"},
    "contract": {"starts_on": "2026-01-01", "ends_on": "2026-12-31"},
    "rate_card": {"effective_from": "2026-06-01"},
    "campaign": {"starts_on": "2026-03-01", "ends_on": "2026-03-31"},
}


class Seeder:
    def __init__(self, store: Store) -> None:
        self.store = store
        self.counter = itertools.count(1)
        self.cache: dict[str, dict[str, Any]] = {}

    def _value(self, entity: str, field: Field, n: int) -> Any:
        preset = PRESETS.get(entity, {})
        if field.name in preset:
            return preset[field.name]
        if field.kind == "ref":
            return self.seed(field.ref or "")["id"]
        if field.kind == "money":
            return 10000
        if field.kind == "int":
            base = (field.minimum or 0) + 1
            return min(base, field.maximum) if field.maximum else base
        if field.kind == "date":
            return "2026-01-15"
        if field.kind == "stamp":
            return "2026-01-15T10:00:00+00:00"
        if field.kind == "choice":
            return field.choices[0]
        if field.kind == "flag":
            return False
        return f"{field.name}-{n}"

    def values(self, entity: str, overrides: dict[str, Any]) -> dict[str, Any]:
        spec = ENTITIES[entity]
        n = next(self.counter)
        values: dict[str, Any] = {}
        for field in spec.fields:
            if field.name in overrides:
                values[field.name] = overrides.pop(field.name)
            elif field.required or field.name in PRESETS.get(entity, {}):
                values[field.name] = self._value(entity, field, n)
        if entity == "extension" and "agent" not in values and "queue" not in values:
            values["agent"] = self.seed("agent")["id"]
        if overrides:
            raise AssertionError(f"unknown overrides for {entity}: {sorted(overrides)}")
        return values

    def seed(self, entity: str, **overrides: Any) -> dict[str, Any]:
        """Create one record; references seed (and cache) their targets."""
        notes = overrides.pop("notes", "")
        values = self.values(entity, overrides)
        if notes:
            values["notes"] = notes
        record = records.create_record(self.store, entity, values, ACTOR)
        self.cache.setdefault(entity, record)
        return record

    def cached(self, entity: str) -> dict[str, Any]:
        if entity not in self.cache:
            return self.seed(entity)
        return self.cache[entity]


def run_cli(db_path: object, capsys: Any, *argv: str) -> tuple[int, str, str]:
    try:
        code = main(["--db", str(db_path), "--actor", ACTOR, *argv])
    except SystemExit as exc:
        code = int(exc.code or 0)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def run_json(db_path: object, capsys: Any, *argv: str) -> tuple[int, Any, str]:
    code, out, err = run_cli(db_path, capsys, "--json", *argv)
    payload = json.loads(out) if out.strip() else None
    return code, payload, err


def entity_sweep_cases() -> list[tuple[str, str]]:
    """(group, entity) pairs for parametrized lifecycle sweeps."""
    from callline.registry import ENTITIES

    return [(spec.group, spec.name) for spec in ENTITIES.values()]


def refused(code: str, fn: Any, *args: Any, **kwargs: Any) -> CalllineError:
    """Assert a call refuses with exactly this stable error code."""
    with pytest.raises(CalllineError) as caught:
        fn(*args, **kwargs)
    assert caught.value.code == code
    return caught.value


def status_of(store: Store, entity: str, code: object) -> str:
    return str(records.get_record(store, entity, code)["status"])


def error_payload(err: str) -> dict[str, Any]:
    """Parse the JSON error object that follows the structured log line."""
    return dict(json.loads(err[err.index("\n{") + 1 :]))


def act(store: Store, name: str, **params: Any) -> dict[str, Any]:
    """Run an action as the test operator; return its result payload."""
    from callline.actions import run_action

    return dict(run_action(store, name, params, ACTOR)["result"])


def report_result(store: Store, name: str, **params: Any) -> dict[str, Any]:
    """Run a report, asserting the envelope names itself consistently."""
    from callline.reports_engine import run_report

    result = run_report(store, name, params)
    assert result["report"] == name and result["row_count"] == len(result["rows"])
    return result


def move_record(store: Store, entity: str, record: dict[str, Any], target: str) -> dict[str, Any]:
    return records.transition_record(store, entity, record["code"], target, ACTOR)


def walk_record(store: Store, entity: str, record: dict[str, Any], *targets: str) -> dict[str, Any]:
    for target in targets:
        record = move_record(store, entity, record, target)
    return record


def named_agent(seeder: Seeder, name: str) -> dict[str, Any]:
    return seeder.seed("agent", name=name, email=f"{name}@example.test", employee_no=name)


def named_queue(seeder: Seeder, name: str) -> dict[str, Any]:
    return seeder.seed("queue", name=name)


def expect_rows(result: dict[str, Any], columns: str, *rows: tuple[Any, ...]) -> None:
    """Whole ordered rows, exact: columns name every key of every row."""
    keys = columns.split()
    assert result["rows"] == [dict(zip(keys, row, strict=True)) for row in rows]


def table_rows(keys: str, *tuples: tuple[Any, ...]) -> list[dict[str, Any]]:
    """Whole ordered rows from compact tuples, keys named once."""
    return [dict(zip(keys.split(), values, strict=True)) for values in tuples]


def row_tuples(result: dict[str, Any], keys: str) -> list[tuple[Any, ...]]:
    """Rows as tuples in named-column order, asserting no column is left out."""
    columns = keys.split()
    assert all(set(row) == set(columns) for row in result["rows"])
    return [tuple(row[column] for column in columns) for row in result["rows"]]


def refuse_action(store: Store, code: str, name: str, **params: Any) -> None:
    """Assert an action refuses with exactly this stable error code."""
    refused(code, act, store, name, **params)


def refusals(store: Store, name: str, *cases: tuple[str, dict[str, Any]]) -> None:
    """A refusal table for one action: (stable code, params) rows, each
    asserted exactly, in order, against the same seeded state."""
    for code, params in cases:
        refuse_action(store, code, name, **params)


def exact(result: dict[str, Any], **expected: Any) -> None:
    """Whole-result equality: every key and figure, nothing extra."""
    assert result == expected


def assert_desk_registered(report_names: Any, action_names: Any, group: str) -> None:
    """Every named report/action is registered under exactly this group."""
    from callline.actions_engine import ACTIONS
    from callline.reports_engine import REPORTS

    assert {n: REPORTS[n].group for n in report_names} == dict.fromkeys(report_names, group)
    assert {n: ACTIONS[n].group for n in action_names} == dict.fromkeys(action_names, group)


def assert_reports_empty_quiet(
    store: Store,
    report_names: Any,
    as_of: str,
    banded: dict[str, tuple[str, list[tuple[Any, ...]]]] | None = None,
) -> None:
    """On an empty database every report is quiet: no alerts, no rows.

    Banded reports return their fixed band rows instead of no rows;
    ``banded`` maps those names to (columns, expected tuples).
    """
    from callline.reports_engine import REPORTS

    for name in report_names:
        params = {
            p: as_of
            if p in ("as_of", "from_date", "on_date")
            else "2026-12-31"
            if "until" in p
            else 14
            for p in REPORTS[name].params
        }
        result = report_result(store, name, **params)
        assert result["alerts"] == 0, name
        if banded and name in banded:
            columns, expected = banded[name]
            assert row_tuples(result, columns) == expected, name
        else:
            assert result["rows"] == [], name


def group_entities(group: str) -> list[str]:
    """Entity names declared for one group, in registry order."""
    return [spec.name for spec in ENTITIES.values() if spec.group == group]


def audit_reports(group: str) -> list[str]:
    """Audit report names registered for one group, derived not restated."""
    from callline.reports import REPORTS

    return sorted(
        name
        for name, spec in REPORTS.items()
        if spec.group == group
        and name.endswith("_audit")
        and not name.endswith(("_ageing_audit", "_monthly_trend_audit"))
    )


def profile_reports(group: str) -> list[str]:
    """Profile report names registered for one group, derived not restated."""
    from callline.reports import REPORTS

    return sorted(
        name
        for name, spec in REPORTS.items()
        if spec.group == group
        and name.endswith(
            (
                "_completeness_profile",
                "_freshness_profile",
                "_weekday_profile",
                "_code_span_profile",
                "_notes_profile",
                "_ref_coverage_profile",
            )
        )
    )


def pin_clock(monkeypatch: Any, stamp: str) -> None:
    """Pin the single clock seam to one ISO stamp for seeded records."""
    from datetime import datetime

    from callline import clock

    moment = datetime.fromisoformat(stamp)
    monkeypatch.setattr(clock, "now", lambda: moment)


def profile2_reports(group: str) -> list[str]:
    """Second-profile report names for one group, derived not restated."""
    from callline.reports import REPORTS

    return sorted(
        name for name, spec in REPORTS.items() if spec.group == group and name.endswith("_profile2")
    )


PINNED = "2026-01-15T10:00:00+00:00"
AS_OF_ARGS = ("--as-of", "2026-01-15")


def cli_empty_reports(db_path: Any, capsys: Any, cases: Any) -> None:
    """Every named report answers empty and quiet through the real CLI.

    ``cases`` yields ``(report_name, extra_argv)`` pairs; the envelope
    must name the report and carry no rows, alerts, or row count.
    """
    for name, extra in cases:
        code, payload, _ = run_json(db_path, capsys, "report", name, *extra)
        assert code == 0, name
        assert payload["report"] == name, name
        assert payload["rows"] == [] and payload["alerts"] == 0, name
        assert payload["row_count"] == 0, name


def profile_cli_cases(entities: Any) -> list[tuple[str, tuple[str, ...]]]:
    """CLI-leaf cases for the five parameter-light profile shapes."""
    cases: list[tuple[str, tuple[str, ...]]] = []
    for entity in entities:
        cases.append((f"{entity}_completeness_profile", ()))
        cases.append((f"{entity}_freshness_profile", AS_OF_ARGS))
        cases.append((f"{entity}_weekday_profile", ()))
        cases.append((f"{entity}_code_span_profile", ()))
        cases.append((f"{entity}_notes_profile", ()))
    return cases


def profile2_cli_cases(entities: Any) -> list[tuple[str, tuple[str, ...]]]:
    """CLI-leaf cases for the four parameter-light profile2 shapes."""
    cases: list[tuple[str, tuple[str, ...]]] = []
    for entity in entities:
        cases.append((f"{entity}_lifecycle_profile2", ()))
        cases.append((f"{entity}_text_span_profile2", ()))
        cases.append((f"{entity}_flag_mix_profile2", ()))
        cases.append((f"{entity}_status_age_profile2", AS_OF_ARGS))
    return cases


def audit_cli_cases(entities: Any) -> list[tuple[str, tuple[str, ...]]]:
    """CLI-leaf cases for the three parameter-light audit shapes."""
    cases: list[tuple[str, tuple[str, ...]]] = []
    for entity in entities:
        cases.append((f"{entity}_status_ledger_audit", ()))
        cases.append((f"{entity}_ageing_audit", AS_OF_ARGS))
        cases.append((f"{entity}_monthly_trend_audit", ()))
    return cases


def assert_profile_scenario(
    store: Store,
    seeder: Seeder,
    monkeypatch: Any,
    entity: str,
    initial: str,
    next_status: str | None,
    prefix: str,
    notes: tuple[str, str, str],
) -> None:
    """Seed three noted records and assert the profile scenario totals.

    One home for the scenario every group runs: notes bands, code span,
    weekday share, lifecycle split, freshness, and completeness must
    agree exactly on the same three records.
    """
    short, medium, long = notes
    pin_clock(monkeypatch, PINNED)
    first = seeder.seed(entity, notes=short)
    second = seeder.seed(entity, notes=medium)
    third = seeder.seed(entity, notes=long)
    assert [first["code"], second["code"], third["code"]] == [
        f"{prefix}-0001",
        f"{prefix}-0002",
        f"{prefix}-0003",
    ]
    if next_status is not None:
        move_record(store, entity, third, next_status)
    notes_result = report_result(store, f"{entity}_notes_profile")
    assert sum(row["records"] for row in notes_result["rows"]) == 3
    assert sum(row["empty_notes"] for row in notes_result["rows"]) == 0
    assert sum(row["short_notes"] for row in notes_result["rows"]) == 1
    assert sum(row["medium_notes"] for row in notes_result["rows"]) == 1
    assert sum(row["long_notes"] for row in notes_result["rows"]) == 1
    total_chars = len(short) + len(medium) + len(long)
    assert sum(row["note_chars"] for row in notes_result["rows"]) == total_chars
    assert max(row["longest_note"] for row in notes_result["rows"]) == len(long)
    span = report_result(store, f"{entity}_code_span_profile")
    assert sum(row["records"] for row in span["rows"]) == 3
    assert sum(row["gaps"] for row in span["rows"]) == 0
    assert min(row["first_number"] for row in span["rows"]) == 1
    assert max(row["last_number"] for row in span["rows"]) == 3
    weekday = report_result(store, f"{entity}_weekday_profile")
    assert sum(row["records"] for row in weekday["rows"]) == 3
    assert all(row["weekday"] == 4 for row in weekday["rows"])
    assert sum(row["share_bp"] for row in weekday["rows"]) == 9999
    lifecycle = report_result(store, f"{entity}_lifecycle_profile2")
    assert sum(row["records"] for row in lifecycle["rows"]) == 3
    assert sum(row["codes"] for row in lifecycle["rows"]) == 3
    assert sum(row["note_chars"] for row in lifecycle["rows"]) == total_chars
    by_status = {row["status"]: row["records"] for row in lifecycle["rows"]}
    if next_status is None:
        assert by_status == {initial: 3}
    else:
        assert by_status == {initial: 2, next_status: 1}
    freshness = report_result(store, f"{entity}_freshness_profile", as_of="2026-01-22")
    assert sum(row["within_week"] for row in freshness["rows"]) == 3
    assert sum(row["stale"] for row in freshness["rows"]) == 0
    assert freshness["alerts"] == 0
    completeness = report_result(store, f"{entity}_completeness_profile")
    assert sum(row["with_notes"] for row in completeness["rows"]) == 3
    assert sum(row["without_notes"] for row in completeness["rows"]) == 0


def assert_profile_scenario2(
    store: Store,
    seeder: Seeder,
    monkeypatch: Any,
    entity: str,
    initial: str,
    label: str,
    flags: Any,
    dated: str | None,
    numeric: str | None,
    refs: Any,
) -> None:
    """Seed three records and assert the second-profile scenario totals.

    One home for the scenario every group runs: text span, flag mix,
    date span, numeric bands, reference coverage, and status age must
    agree exactly on the same three records.
    """
    pin_clock(monkeypatch, PINNED)
    records = [seeder.seed(entity) for _ in range(3)]
    assert all(record["status"] == initial for record in records)
    text = report_result(store, f"{entity}_text_span_profile2")
    assert sum(row["records"] for row in text["rows"]) == 3
    labels = {str(record[label]) for record in records if record[label]}
    assert sum(row["distinct_labels"] for row in text["rows"]) == len(labels)
    lengths = [len(str(record[label])) if record[label] else 0 for record in records]
    assert min(row["shortest_label"] for row in text["rows"]) == min(lengths)
    assert max(row["longest_label"] for row in text["rows"]) == max(lengths)
    mix = report_result(store, f"{entity}_flag_mix_profile2")
    for flag in flags:
        on = sum(1 for record in records if record[flag])
        assert sum(row[f"{flag}_on"] for row in mix["rows"]) == on
        assert sum(row[f"{flag}_off"] for row in mix["rows"]) == 3 - on
    if dated is not None:
        span = report_result(store, f"{entity}_date_span_profile2", as_of="2026-01-15")
        assert sum(row["records"] for row in span["rows"]) == 3
        days = {str(record[dated])[:10] for record in records if record[dated]}
        assert sum(row["distinct_days"] for row in span["rows"]) == len(days)
        before = sum(
            1 for record in records if record[dated] and str(record[dated])[:10] < "2026-01-15"
        )
        assert sum(row["before_as_of"] for row in span["rows"]) == before
        assert sum(row["from_as_of"] for row in span["rows"]) == 3 - before - sum(
            1 for record in records if not record[dated]
        )
    if numeric is not None:
        bands = report_result(store, f"{entity}_numeric_bands_profile2")
        values = [record[numeric] or 0 for record in records]
        assert sum(row[f"total_{numeric}"] for row in bands["rows"]) == sum(values)
        assert max(row[f"max_{numeric}"] for row in bands["rows"]) == max(values)
        band_total = sum(
            row["zero_band"] + row["small_band"] + row["medium_band"] + row["large_band"]
            for row in bands["rows"]
        )
        assert band_total == 3
    if refs:
        coverage = report_result(store, f"{entity}_ref_coverage_profile")
        for field, linked in refs:
            assert sum(row[f"linked_{field}"] for row in coverage["rows"]) == 3 * linked
            targets = sum(row[f"targets_{field}"] for row in coverage["rows"])
            assert targets == (3 if linked else 0)
    age = report_result(store, f"{entity}_status_age_profile2", as_of="2026-04-15")
    assert sum(row["records"] for row in age["rows"]) == 3
    assert all(row["oldest_age_days"] == 89 for row in age["rows"])
    assert all(row["avg_age_days_x10"] == 890 for row in age["rows"])


def assert_profile_cli_scenario(
    db_path: Any, capsys: Any, monkeypatch: Any, entity: str, initial: str, prefix: str
) -> None:
    """Seed one noted record and assert the profile CLI scenario exactly.

    One home for the CLI scenario every group runs: notes, freshness
    at two as-of dates, lifecycle share, and the bad-date refusal.
    """
    pin_clock(monkeypatch, PINNED)
    store = Store.open(db_path)
    try:
        record = Seeder(store).seed(entity, notes="cli scenario note")
    finally:
        store.close()
    assert record["code"] == f"{prefix}-0001"
    assert record["status"] == initial
    code, out, _ = run_cli(db_path, capsys, "report", f"{entity}_notes_profile")
    assert code == 0
    assert initial in out
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_notes_profile")
    assert code == 0
    assert payload["row_count"] == 1
    assert payload["rows"][0]["short_notes"] == 1
    assert payload["rows"][0]["note_chars"] == 17
    code, payload, _ = run_json(
        db_path, capsys, "report", f"{entity}_freshness_profile", "--as-of", "2026-01-15"
    )
    assert code == 0 and payload["alerts"] == 0
    assert payload["rows"][0]["today"] == 1
    code, payload, _ = run_json(
        db_path, capsys, "report", f"{entity}_freshness_profile", "--as-of", "2026-06-01"
    )
    assert code == 1 and payload["alerts"] == 1
    assert payload["rows"][0]["stale"] == 1
    code, payload, _ = run_json(db_path, capsys, "report", f"{entity}_lifecycle_profile2")
    assert code == 0
    assert payload["rows"][0]["share_bp"] == 10000
    assert payload["rows"][0]["codes"] == 1
    code, out, err = run_cli(
        db_path, capsys, "report", f"{entity}_freshness_profile", "--as-of", "bogus"
    )
    assert code == 2
    assert "bad_date" in err


def assert_export_import_profile(
    store: Store,
    seeder: Seeder,
    monkeypatch: Any,
    tmp_path: Any,
    entity: str,
    initial: str,
    prefix: str,
) -> None:
    """Seed one noted record and assert export/import round-trips exactly.

    One home for the export scenario every group runs: enriched export,
    file round-trip, idempotent re-import, and profile agreement.
    """
    from callline import records, transfer

    pin_clock(monkeypatch, PINNED)
    record = seeder.seed(entity, notes="export scenario note")
    assert record["code"] == f"{prefix}-0001"
    assert record["status"] == initial
    payload = transfer.enrich_ref_codes(store, transfer.export_data(store))
    assert payload["format"] == "callline-export"
    exported = payload["entities"][entity]
    assert [row["code"] for row in exported] == [record["code"]]
    path = tmp_path / f"{entity}-export.json"
    transfer.write_json_file(path, payload)
    other = Store.open(tmp_path / f"{entity}-other.db")
    try:
        summary = transfer.import_data(other, transfer.read_json_file(path), ACTOR)
        assert summary["failures"] == []
        assert summary["created"] >= 1
        rows, total = records.list_records(other, entity)
        assert total == 1
        assert rows[0]["code"] == record["code"]
        assert rows[0]["status"] == initial
        assert rows[0]["notes"] == "export scenario note"
        notes = report_result(other, f"{entity}_notes_profile")
        assert notes["rows"][0]["records"] == 1
        assert notes["rows"][0]["short_notes"] == 1
        assert notes["rows"][0]["note_chars"] == 20
        lifecycle = report_result(other, f"{entity}_lifecycle_profile2")
        assert lifecycle["rows"][0]["share_bp"] == 10000
        assert lifecycle["rows"][0]["codes"] == 1
        again = transfer.import_data(other, transfer.read_json_file(path), ACTOR)
        assert again["created"] == 0
        assert len(again["failures"]) == summary["created"]
    finally:
        other.close()


def assert_audit_empty(store: Store, report_names: Any) -> None:
    """Every audit report is empty and quiet on a fresh database."""
    for name in report_names:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["rows"] == [] and result["alerts"] == 0, name


def assert_audit_ledgers(store: Store, seeder: Seeder, entities: Any) -> None:
    """Seeded status ledgers carry exact codes and near-full shares."""
    for entity in entities:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_status_ledger_audit")
        rows = [row for row in result["rows"] if row["status"] == record["status"]]
        assert rows and rows[0]["records"] >= 1, entity
        assert sum(row["share_bp"] for row in result["rows"]) >= 9990, entity
        assert rows[0]["codes"] == rows[0]["records"], entity


def assert_audit_seeded(store: Store, seeder: Seeder, entities: Any, report_names: Any) -> None:
    """With every entity seeded, each audit report returns record rows."""
    for entity in entities:
        seeder.seed(entity)
    for name in report_names:
        params = {"as_of": "2026-01-15"} if "horizon" in name else {}
        result = report_result(store, name, **params)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name


def assert_guarded_move(
    store: Store, seeder: Seeder, name: str, entity: str, path: Any, target: str
) -> None:
    """Walk the declared path, then the guarded move lands on target."""
    record = seeder.seed(entity)
    for step in path:
        record = move_record(store, entity, record, step)
    result = act(store, name, **{entity: record["code"], "reason": "audit review complete"})
    assert result["status"] == target
    assert result[entity] == record["code"]


def assert_guarded_refusal(store: Store, seeder: Seeder, name: str, entity: str) -> None:
    """A short reason refuses with the entity's stable reason code."""
    record = seeder.seed(entity)
    refused(
        f"{entity}_reason_short", act, store, name, **{entity: record["code"], "reason": "short"}
    )


def assert_ageing_empty(store: Store, entities: Any) -> None:
    for entity in entities:
        result = report_result(store, f"{entity}_ageing_audit", as_of="2026-01-15")
        assert result["rows"] == [] and result["alerts"] == 0, entity


def assert_ageing_bands(store: Store, seeder: Seeder, entities: Any) -> None:
    for entity in entities:
        record = seeder.seed(entity)
        result = report_result(store, f"{entity}_ageing_audit", as_of="2026-01-15")
        row = next(r for r in result["rows"] if r["status"] == record["status"])
        bands = row["within_week"] + row["within_month"] + row["within_quarter"] + row["older"]
        assert bands == row["records"] >= 1, entity
        assert row["dwell_hours_total"] >= 0 and row["dwell_hours_max"] >= 0, entity


def assert_ageing_future(store: Store, seeder: Seeder, entities: Any) -> None:
    for entity in entities:
        seeder.seed(entity)
        result = report_result(store, f"{entity}_ageing_audit", as_of="2027-06-01")
        assert sum(r["older"] for r in result["rows"]) >= 1, entity
        assert result["alerts"] >= 1, entity


def assert_trend_exact(store: Store, seeder: Seeder, entity: str) -> None:
    record = seeder.seed(entity)
    result = report_result(store, f"{entity}_monthly_trend_audit")
    assert sum(r["records"] for r in result["rows"]) >= 1
    assert all(len(r["month"]) == 7 for r in result["rows"])
    row = next(r for r in result["rows"] if r["status"] == record["status"])
    assert row["share_bp"] > 0
    assert row["first_created"] <= row["last_created"]


def assert_dependents_empty(store: Store, report_names: Any) -> None:
    for name in report_names:
        result = report_result(store, name)
        assert result["rows"] == [] and result["alerts"] == 0, name


def assert_dependents_seeded(
    store: Store, seeder: Seeder, entities: Any, report_names: Any
) -> None:
    for entity in entities:
        seeder.seed(entity)
    for name in report_names:
        result = report_result(store, name)
        assert result["row_count"] >= 1, name
        assert all("records" in row for row in result["rows"]), name
        assert sum(row["records"] for row in result["rows"]) >= 1, name


def assert_second_edge(
    store: Store, seeder: Seeder, name: str, entity: str, allowed: str, target: str
) -> None:
    record = seeder.seed(entity)
    assert record["status"] == allowed
    result = act(store, name, **{entity: record["code"], "reason": "dependent review done"})
    assert result["status"] == target and result[entity] == record["code"]
    refused(
        f"{entity}_not_{allowed}",
        act,
        store,
        name,
        **{entity: record["code"], "reason": "dependent review done"},
    )


def assert_ledger_exact(store: Store, seeder: Seeder, entity: str) -> None:
    record = seeder.seed(entity)
    ledger = report_result(store, f"{entity}_status_ledger_audit")
    row = next(r for r in ledger["rows"] if r["status"] == record["status"])
    assert row["records"] >= 1 and row["codes"] == row["records"]
    assert row["first_created"] <= row["last_created"]


def assurance_reports(group: str) -> list[str]:
    """Assurance report names for one group, derived not restated."""
    from callline.reports import REPORTS

    return sorted(
        name
        for name, spec in REPORTS.items()
        if spec.group == group and name.endswith("_assurance")
    )


def assert_assurance_scenario(store: Store, seeder: Seeder, monkeypatch: Any, entity: str) -> None:
    """Seed two records and assert every assurance shape exactly."""
    pin_clock(monkeypatch, PINNED)
    first = seeder.seed(entity, notes="assurance check note")
    second = seeder.seed(entity)
    assert first["status"] == second["status"]
    code = report_result(store, f"{entity}_code_integrity_assurance")
    expect_rows(
        code,
        "status records distinct_codes duplicate_codes first_code last_code empty_notes noted",
        (first["status"], 2, 2, 0, first["code"], second["code"], 1, 1),
    )
    assert code["alerts"] == 0
    coverage = report_result(store, f"{entity}_field_coverage_assurance")
    assert len(coverage["rows"]) == 1
    row = coverage["rows"][0]
    assert row["status"] == first["status"] and row["records"] == 2
    for field in ENTITIES[entity].fields:
        filled = sum(1 for record in (first, second) if record[field.name] not in (None, ""))
        assert row[f"filled_{field.name}"] == filled, field.name
    refs = report_result(store, f"{entity}_ref_integrity_assurance")
    assert len(refs["rows"]) == 1
    ref_row = refs["rows"][0]
    assert ref_row["refs_declared"] == len(ENTITIES[entity].ref_fields())
    for field in ENTITIES[entity].ref_fields():
        linked = sum(1 for record in (first, second) if record[field.name] is not None)
        assert ref_row[f"linked_{field.name}"] == linked, field.name
        assert ref_row[f"unlinked_{field.name}"] == 2 - linked, field.name
        targets = {record[field.name] for record in (first, second) if record[field.name]}
        assert ref_row[f"targets_{field.name}"] == len(targets), field.name
    stamps = report_result(store, f"{entity}_timestamp_integrity_assurance", as_of="2026-01-15")
    expect_rows(
        stamps,
        "status records created_after_as_of updated_before_created same_day_updates "
        "dwell_hours_total dwell_hours_max first_created last_updated",
        (first["status"], 2, 0, 0, 2, 0, 0, PINNED, PINNED),
    )
    assert stamps["alerts"] == 0


def assert_assurance_note(store: Store, seeder: Seeder, entity: str) -> None:
    """Attest a plain record exactly; short and repeat notes refuse."""
    record = seeder.seed(entity)
    refused(
        f"{entity}_reason_short",
        act,
        store,
        f"{entity}_assurance_note",
        **{entity: record["code"], "reason": "short"},
    )
    result = act(
        store, f"{entity}_assurance_note", **{entity: record["code"], "reason": "checked and sound"}
    )
    assert result == {entity: record["code"], "status": record["status"], "notes_chars": 17}
    refused(
        f"{entity}_already_noted",
        act,
        store,
        f"{entity}_assurance_note",
        **{entity: record["code"], "reason": "checked again here"},
    )


def control_reports(group: str) -> list[str]:
    """Control report names for one group, derived not restated."""
    from callline.reports import REPORTS

    return sorted(
        name for name, spec in REPORTS.items() if spec.group == group and name.endswith("_control")
    )


def assert_control_scenario(store: Store, seeder: Seeder, monkeypatch: Any, entity: str) -> None:
    """Seed two records and assert every control shape's totals."""
    pin_clock(monkeypatch, PINNED)
    first = seeder.seed(entity, notes="control check note")
    second = seeder.seed(entity)
    spec = ENTITIES[entity]
    choice = report_result(store, f"{entity}_choice_mix_control")
    assert sum(row["records"] for row in choice["rows"]) == 2
    if any(field.kind == "choice" for field in spec.fields):
        assert sum(row["share_bp"] for row in choice["rows"]) >= 9990
    numeric = report_result(store, f"{entity}_numeric_span_control")
    assert len(numeric["rows"]) == 1 and numeric["rows"][0]["records"] == 2
    for field in spec.fields:
        if field.kind in ("int", "money"):
            values = [record[field.name] or 0 for record in (first, second)]
            row = numeric["rows"][0]
            assert row[f"total_{field.name}"] == sum(values), field.name
            present = [
                record[field.name] for record in (first, second) if record[field.name] is not None
            ]
            assert row[f"span_{field.name}"] == (max(present) - min(present) if present else 0)
            assert row[f"zero_{field.name}"] == sum(
                1 for record in (first, second) if record[field.name] == 0
            )
            assert row[f"missing_{field.name}"] == sum(
                1 for record in (first, second) if record[field.name] is None
            )
    dated = any(field.kind in ("date", "stamp") for field in spec.fields)
    window = report_result(
        store, f"{entity}_date_window_control", **({"as_of": "2026-01-15"} if dated else {})
    )
    assert sum(row["records"] for row in window["rows"]) == 2
    labels = report_result(store, f"{entity}_label_duplicates_control")
    assert len(labels["rows"]) == 1
    label_row = labels["rows"][0]
    distinct = len({r[spec.label_field] for r in (first, second) if r[spec.label_field]})
    assert label_row["distinct_labels"] == distinct
    labelled = sum(1 for r in (first, second) if r[spec.label_field])
    assert label_row["duplicate_labels"] == labelled - distinct
    mix = report_result(store, f"{entity}_ref_status_mix_control")
    assert sum(row["records"] for row in mix["rows"]) == 2
    dwell = report_result(store, f"{entity}_dwell_bands_control")
    expect_rows(
        dwell,
        "status records same_hour within_day within_week over_week dwell_hours_max",
        (first["status"], 2, 2, 0, 0, 0, 0),
    )


def assert_control_note_clear(store: Store, seeder: Seeder, entity: str) -> None:
    """Clear a noted record exactly; blank and short reasons refuse."""
    record = seeder.seed(entity, notes="note to clear here")
    refused(
        f"{entity}_reason_short",
        act,
        store,
        f"{entity}_control_note_clear",
        **{entity: record["code"], "reason": "short"},
    )
    result = act(
        store,
        f"{entity}_control_note_clear",
        **{entity: record["code"], "reason": "clearing after review"},
    )
    assert result == {entity: record["code"], "status": record["status"], "cleared_chars": 18}
    refused(
        f"{entity}_no_note",
        act,
        store,
        f"{entity}_control_note_clear",
        **{entity: record["code"], "reason": "clearing after review"},
    )


LITERAL_NOTES = (
    ("alpha note", "beta", ""),
    ("one", "two notes", "three notes here", "", "five"),
    ("one", "two notes", "three notes here", "", "five", "six notes", ""),
    ("one", "two notes", "three notes here", "", "five", "six notes", "", "eight", ""),
    ("one", "two notes", "three notes here", "", "five", "six notes", "", "eight", "", "ten", ""),
)


def seed_literal_scenario(store: Store, seeder: Seeder, entity: str, variant: bool | int) -> None:
    """Seed a literal scenario: exact (3), variant (5), variant2 (7), variant3 (9), variant4 (11)."""
    level = int(variant)
    records = [seeder.seed(entity, notes=note) for note in LITERAL_NOTES[level]]
    targets = list(ENTITIES[entity].transitions.get(records[0]["status"], ()))
    if targets:
        for record in records[len(records) - level - 1 :]:
            move_record(store, entity, record, targets[0])


def assert_literal_case(
    store: Store,
    seeder: Seeder,
    monkeypatch: Any,
    variant: bool | int,
    entity: str,
    name: str,
    params: Any,
    columns: str,
    rows: Any,
    alerts: int,
) -> None:
    """Run one literal exact/variant case against its seeded scenario."""
    pin_clock(monkeypatch, PINNED)
    seed_literal_scenario(store, seeder, entity, variant)
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts


def literal_columns(entity: str, suffix: str) -> str:
    """Report columns for one assurance/control shape, derived from the spec.

    The builders declare these columns from the same declared fields, so
    literal tables name only the shape instead of restating every column;
    row tuples still assert exact values in exact column order.
    """
    spec = ENTITIES[entity]
    if suffix == "code_integrity_assurance":
        return (
            "status records distinct_codes duplicate_codes first_code last_code empty_notes noted"
        )
    if suffix == "field_coverage_assurance":
        filled = " ".join(f"filled_{field.name}" for field in spec.fields)
        return f"status records {filled}"
    if suffix == "ref_integrity_assurance":
        refs = " ".join(
            f"linked_{field.name} unlinked_{field.name} targets_{field.name}"
            for field in spec.ref_fields()
        )
        return f"status records refs_declared {refs}".rstrip()
    if suffix == "timestamp_integrity_assurance":
        return (
            "status records created_after_as_of updated_before_created "
            "same_day_updates dwell_hours_total dwell_hours_max "
            "first_created last_updated"
        )
    if suffix == "choice_mix_control":
        choice = next((field for field in spec.fields if field.kind == "choice"), None)
        if choice is None:
            return "status records choices_declared"
        return f"{choice.name} status records share_bp"
    if suffix == "numeric_span_control":
        spans = " ".join(
            f"total_{field.name} span_{field.name} zero_{field.name} missing_{field.name}"
            for field in spec.fields
            if field.kind in ("int", "money")
        )
        return f"status records {spans}".rstrip()
    if suffix == "date_window_control":
        dated = next((f for f in spec.fields if f.kind in ("date", "stamp")), None)
        if dated is None:
            return "status records dated_fields"
        return "status records before_as_of within_30d within_90d later missing earliest latest"
    if suffix == "label_duplicates_control":
        return (
            "status records distinct_labels duplicate_labels "
            "shortest_label longest_label blank_labels"
        )
    if suffix == "ref_status_mix_control":
        refs = spec.ref_fields()
        if not refs:
            return "status records refs_declared"
        return f"status {refs[0].name}_status records targets"
    if suffix == "dwell_bands_control":
        return "status records same_hour within_day within_week over_week dwell_hours_max"
    raise AssertionError(f"unknown literal shape {suffix}")


LITERAL_SUFFIXES = {
    "code_integrity_assurance",
    "field_coverage_assurance",
    "ref_integrity_assurance",
    "timestamp_integrity_assurance",
    "choice_mix_control",
    "numeric_span_control",
    "date_window_control",
    "label_duplicates_control",
    "ref_status_mix_control",
    "dwell_bands_control",
}


def run_literal_case(
    store: Store, seeder: Seeder, monkeypatch: Any, variant: bool | int, case: Any
) -> None:
    """Run a compact literal case, filling omitted params/alerts defaults.

    Compact shapes: (entity, name, columns, rows) when params are empty
    and alerts zero, (entity, name, params, columns, rows) when only
    alerts are zero, otherwise the full six-field shape. Assurance and
    control shapes may instead name only the suffix: (entity, suffix,
    rows), (entity, suffix, params, rows), or with alerts appended;
    the report name and columns derive from the entity spec.
    """
    if case[1] in LITERAL_SUFFIXES:
        entity, suffix = case[0], case[1]
        name = f"{entity}_{suffix}"
        columns = literal_columns(entity, suffix)
        if len(case) == 3:
            params, rows, alerts = {}, case[2], 0
        elif len(case) == 4:
            params, rows, alerts = case[2], case[3], 0
        else:
            params, rows, alerts = case[2], case[3], case[4]
    elif len(case) == 4:
        entity, name, columns, rows = case
        params, alerts = {}, 0
    elif len(case) == 5:
        entity, name, params, columns, rows = case
        alerts = 0
    else:
        entity, name, params, columns, rows, alerts = case
    assert_literal_case(
        store, seeder, monkeypatch, variant, entity, name, params, columns, rows, alerts
    )
