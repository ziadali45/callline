"""Second profile scenario exact tests for the facilities group."""

from __future__ import annotations

import pytest

from harness import assert_profile_scenario2

SCENARIO = [
    ("site", "planned", "name", [], "opened_on", "capacity_seats", []),
    ("workstation", "available", "site", [], None, None, [("site", 1), ("agent", 0)]),
    ("headset_asset", "in_stock", "serial", [], "purchased_on", "cost", [("agent", 0)]),
    ("software_license", "active", "product", [], "expires_on", "seats", [("vendor", 0)]),
    ("vendor", "prospect", "name", [], None, "payment_terms_days", []),
    ("purchase_order", "draft", "vendor", [], "ordered_on", "amount", [("vendor", 1)]),
]


@pytest.mark.parametrize("entity,initial,label,flags,dated,numeric,refs", SCENARIO)
def test_facilities_profile_scenario2_exact(
    store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
):
    assert_profile_scenario2(
        store, seeder, monkeypatch, entity, initial, label, flags, dated, numeric, refs
    )
