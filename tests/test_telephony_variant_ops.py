"""Variant scenario exact tests for the telephony group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_telephony_review_ops import seed_telephony_review


def seed_telephony_variant(seeder, store):
    seed_telephony_review(seeder, store)

    site = seeder.seed("site", name="East", capacity_seats=35)
    move_record(store, "site", site, "active")
    trunk = seeder.seed(
        "trunk",
        name="East Primary",
        provider="telco-c",
        channels=20,
        monthly_cost=70000,
        site=site["id"],
    )
    trunk2 = seeder.seed(
        "trunk",
        name="East Backup",
        provider="telco-a",
        channels=8,
        monthly_cost=32000,
        site=site["id"],
    )
    move_record(store, "trunk", trunk, "active")
    move_record(store, "trunk", trunk2, "active")
    move_record(store, "trunk", trunk2, "suspended")
    agent = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    queue = seeder.seed("queue", name="East Support", channel="voice")
    move_record(store, "queue", queue, "active")
    extension = seeder.seed("extension", number="3001", agent=agent["id"], site=site["id"])
    extension2 = seeder.seed("extension", number="3002", queue=queue["id"], site=site["id"])
    seeder.seed("extension", number="3003", site=site["id"])
    move_record(store, "extension", extension, "assigned")
    move_record(store, "extension", extension2, "assigned")
    move_record(store, "extension", extension2, "disabled")
    flow = seeder.seed(
        "ivr_flow", name="East Menu", queue=queue["id"], version=2, entry_number="0802"
    )
    move_record(store, "ivr_flow", flow, "testing")
    move_record(store, "ivr_flow", flow, "live")
    seeder.seed("ivr_node", flow=flow["id"], name="Welcome", kind="prompt", digit="0")
    seeder.seed("ivr_node", flow=flow["id"], name="Billing", kind="transfer", digit="1")
    node = seeder.seed("ivr_node", flow=flow["id"], name="Legacy", kind="menu", digit="9")
    move_record(store, "ivr_node", node, "retired")
    disp = seeder.seed("disposition", name="East Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=agent["id"], disposition=disp["id"], talk_seconds=300
    )
    recording = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=330,
        recorded_at="2026-01-14T12:00:00+00:00",
        retention_until="2026-07-14",
        consent=True,
    )
    move_record(store, "recording", recording, "reviewed")
    seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=90,
        recorded_at="2026-01-14T13:00:00+00:00",
        retention_until="2026-04-14",
        consent=False,
    )
    policy = seeder.seed(
        "retention_policy",
        name="East Calls",
        category="calls",
        retain_days=180,
        legal_basis="contract",
    )
    move_record(store, "retention_policy", policy, "active")
    seeder.seed(
        "retention_policy",
        name="East Legal",
        category="legal",
        retain_days=3650,
        legal_basis="statute",
    )


def test_trunk_provider_cost_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "trunk_provider_cost_review"),
        "provider trunks active channels monthly_cost cost_per_channel ",
        ("telco-a", 3, 2, 50, 158000, 3160),
        ("telco-c", 1, 1, 20, 70000, 3500),
        ("telco-b", 1, 0, 10, 40000, 4000),
    )


def test_extension_site_mix_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "extension_site_mix_review"),
        "site status extensions agents queues ",
        ("SIT-0001", "assigned", 1, 1, 0),
        ("SIT-0001", "disabled", 1, 0, 1),
        ("SIT-0002", "available", 1, 1, 0),
        ("SIT-0003", "assigned", 1, 1, 0),
        ("SIT-0003", "available", 1, 1, 0),
        ("SIT-0003", "disabled", 1, 0, 1),
    )


def test_ivr_flow_node_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "ivr_flow_node_review"),
        "flow name status version nodes active_nodes ",
        ("IVR-0001", "Main Menu", "live", 3, 3, 2),
        ("IVR-0002", "Sales Menu", "draft", 1, 1, 1),
        ("IVR-0003", "East Menu", "live", 2, 3, 2),
    )


def test_ivr_node_type_mix_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "ivr_node_type_mix_review"),
        "kind nodes active flows ",
        ("menu", 2, 0, 2),
        ("prompt", 3, 3, 3),
        ("transfer", 2, 2, 2),
    )


def test_recording_consent_mix_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "recording_consent_mix_review"),
        "consent status recordings duration_seconds earliest_retention ",
        (0, "legal_hold", 1, 600, "2027-06-01"),
        (0, "stored", 1, 90, "2026-04-14"),
        (1, "deleted", 1, 60, "2025-01-15"),
        (1, "reviewed", 2, 450, "2026-02-01"),
        (1, "stored", 1, 300, "2026-01-10"),
    )


def test_retention_category_review_variant_exact(store, seeder):
    seed_telephony_variant(seeder, store)
    expect_rows(
        report_result(store, "retention_category_review"),
        "category policies active shortest_days longest_days ",
        ("calls", 3, 2, 90, 365),
        ("legal", 2, 1, 2555, 3650),
    )
