"""Second profile scenario exact tests for the compliance group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("compliance_check", "scheduled", "name", [], "due_on", None, []),
    ("audit_finding", "open", "compliance_check", [], "found_on", None, [("compliance_check", 1)]),
    ("data_request", "received", "requester_ref", [], "received_on", None, []),
    ("breach_incident", "reported", "title", ["notified"], "discovered_at", "records_affected", []),
    ("consent_record", "active", "customer_ref", ["granted"], "captured_at", None, []),
    ("complaint", "received", "client", [], "received_at", None, [("client", 0)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_compliance_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
