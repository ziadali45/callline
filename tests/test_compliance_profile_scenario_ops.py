"""Profile scenario exact tests for the compliance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario, cli_empty_reports

SHORT = "short compliance note"
MEDIUM = "medium compliance note with enough detail to pass forty chars"
LONG = "long compliance note " + "x" * 170

SCENARIO = [
    ("compliance_check", "scheduled", "in_progress", "CCK"),
    ("audit_finding", "open", "in_progress", "AUF"),
    ("data_request", "received", "in_progress", "DAR"),
    ("breach_incident", "reported", "contained", "BRI"),
    ("consent_record", "active", "withdrawn", "CNS"),
    ("complaint", "received", "investigating", "CPL"),
]


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_compliance_profile_scenario_exact(
    store, seeder, monkeypatch, entity, initial, next_status, prefix
):
    assert_profile_scenario(
        store,
        seeder,
        monkeypatch,
        entity,
        initial,
        next_status,
        prefix,
        (SHORT, MEDIUM, LONG),
    )


@pytest.mark.parametrize("entity,initial,next_status,prefix", SCENARIO)
def test_compliance_profile_scenario_cli_exact(
    db_path, capsys, entity, initial, next_status, prefix
):
    cli_empty_reports(
        db_path,
        capsys,
        [
            (f"{entity}_notes_profile", ()),
            (f"{entity}_lifecycle_profile2", ()),
            (f"{entity}_freshness_profile", ("--as-of", "2026-01-15")),
        ],
    )
