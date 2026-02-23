"""Profile CLI scenario exact tests for the clients group."""

from __future__ import annotations

import pytest

from harness import assert_profile_cli_scenario

SCENARIO = [
    ("client", "prospect", "CLI"),
    ("contract", "draft", "CON"),
    ("rate_card", "draft", "RAT"),
    ("client_invoice", "draft", "INV"),
    ("invoice_line", "open", "INL"),
    ("credit_note", "draft", "CRN"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_clients_profile_cli_scenario_exact(db_path, capsys, monkeypatch, entity, initial, prefix):
    assert_profile_cli_scenario(db_path, capsys, monkeypatch, entity, initial, prefix)
