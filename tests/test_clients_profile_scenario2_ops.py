"""Second profile scenario exact tests for the clients group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("client", "prospect", "name", [], None, "credit_limit", []),
    ("contract", "draft", "name", [], "starts_on", "monthly_fee", [("client", 1)]),
    ("rate_card", "draft", "name", [], "effective_from", "per_minute", [("contract", 1)]),
    ("client_invoice", "draft", "contract", [], "period_start", "subtotal", [("contract", 1)]),
    ("invoice_line", "open", "invoice", [], None, "quantity", [("invoice", 1)]),
    ("credit_note", "draft", "invoice", [], "issued_on", "amount", [("invoice", 1)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_clients_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
