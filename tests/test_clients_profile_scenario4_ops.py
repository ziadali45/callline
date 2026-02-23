"""Export/import profile scenario tests for the clients group."""

from __future__ import annotations

import pytest

from harness import assert_export_import_profile

SCENARIO = [
    ("client", "prospect", "CLI"),
    ("contract", "draft", "CON"),
    ("rate_card", "draft", "RAT"),
    ("client_invoice", "draft", "INV"),
    ("invoice_line", "open", "INL"),
    ("credit_note", "draft", "CRN"),
]


@pytest.mark.parametrize("entity,initial,prefix", SCENARIO)
def test_clients_export_import_profile_exact(
    store, seeder, monkeypatch, tmp_path, entity, initial, prefix
):
    assert_export_import_profile(store, seeder, monkeypatch, tmp_path, entity, initial, prefix)
