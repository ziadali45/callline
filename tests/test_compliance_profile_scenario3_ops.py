"""Profile CLI scenario exact tests for the compliance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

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
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
