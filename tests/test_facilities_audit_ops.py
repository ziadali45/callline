"""Audit depth tests for the facilities group: exact ledgers and guarded moves."""

from __future__ import annotations

import pytest

from harness import (
    assert_audit_empty,
    assert_audit_ledgers,
    assert_audit_seeded,
    assert_guarded_move,
    assert_guarded_refusal,
    audit_reports,
    group_entities,
)

REPORTS = audit_reports("facilities")
ENTITIES = group_entities("facilities")
ACTIONS = [
    ("site_audit_closed_guard", "site", ["active"], "closed"),
    ("workstation_audit_available_guard", "workstation", ["maintenance"], "available"),
    ("headset_asset_audit_in_stock_guard", "headset_asset", ["repair"], "in_stock"),
    (
        "software_license_audit_cancelled_guard",
        "software_license",
        ["expiring", "expired"],
        "cancelled",
    ),
    ("vendor_audit_active_guard", "vendor", ["active", "suspended"], "active"),
    (
        "purchase_order_audit_cancelled_guard",
        "purchase_order",
        ["approved", "received", "invoiced"],
        "cancelled",
    ),
]


def test_audit_reports_empty_quiet(store):
    assert_audit_empty(store, REPORTS)


def test_audit_status_ledgers_exact(store, seeder):
    assert_audit_ledgers(store, seeder, ENTITIES)


def test_audit_reports_seeded_rows(store, seeder):
    assert_audit_seeded(store, seeder, ENTITIES, REPORTS)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move(store, seeder, name, entity, path, target):
    assert_guarded_move(store, seeder, name, entity, path, target)


@pytest.mark.parametrize("name,entity,path,target", ACTIONS)
def test_audit_guarded_move_refusals(store, seeder, name, entity, path, target):
    assert_guarded_refusal(store, seeder, name, entity)
