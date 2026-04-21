"""Dependent rollups and second-edge guards for the facilities group."""

from __future__ import annotations

import pytest

from harness import (
    assert_dependents_empty,
    assert_dependents_seeded,
    assert_ledger_exact,
    assert_second_edge,
)

REPORTS = [
    "site_dependents_audit",
    "workstation_parent_context_audit",
    "headset_asset_parent_context_audit",
    "software_license_parent_context_audit",
    "vendor_dependents_audit",
    "purchase_order_parent_context_audit",
]
ENTITIES = ["site", "workstation", "headset_asset", "software_license", "vendor", "purchase_order"]
ACTIONS = [
    ("site_audit_active_guard", "site", "planned", "active"),
    ("workstation_audit_assigned_guard", "workstation", "available", "assigned"),
    ("headset_asset_audit_issued_guard", "headset_asset", "in_stock", "issued"),
    ("software_license_audit_expiring_guard", "software_license", "active", "expiring"),
    ("purchase_order_audit_approved_guard", "purchase_order", "draft", "approved"),
]


def test_dependents_reports_empty_quiet(store):
    assert_dependents_empty(store, REPORTS)


def test_dependents_reports_seeded(store, seeder):
    assert_dependents_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,allowed,target", ACTIONS)
def test_second_edge_guarded_move(store, seeder, name, entity, allowed, target):
    assert_second_edge(store, seeder, name, entity, allowed, target)


@pytest.mark.parametrize("entity", ENTITIES)
def test_dependents_ledger_exact(store, seeder, entity):
    assert_ledger_exact(store, seeder, entity)
