"""Profile CLI scenario exact tests for the compliance group."""

from __future__ import annotations

import pytest

from callline.store import Store
from harness import Seeder, pin_clock, run_cli, run_json

PINNED = "2026-01-15T10:00:00+00:00"

SCENARIO = [
    ("compliance_check", "scheduled", "CCK"),
    ("audit_finding", "open", "AUF"),
    ("data_request", "received", "DAR"),
    ("breach_incident", "reported", "BRI"),
    ("consent_record", "active", "CNS"),
    ("complaint", "received", "CPL"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_compliance_profile_cli_scenario_exact(
    db_path, capsys, monkeypatch, entity, initial, prefix
):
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
        db_path,
        capsys,
        "report",
        f"{entity}_freshness_profile",
        "--as-of",
        "2026-01-15",
    )
    assert code == 0 and payload["alerts"] == 0
    assert payload["rows"][0]["today"] == 1
    code, payload, _ = run_json(
        db_path,
        capsys,
        "report",
        f"{entity}_freshness_profile",
        "--as-of",
        "2026-06-01",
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
