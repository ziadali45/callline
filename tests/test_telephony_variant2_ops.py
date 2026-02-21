"""Second variant scenario exact tests for the telephony group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_telephony_variant_ops import seed_telephony_variant


def seed_telephony_variant2(seeder, store):
    seed_telephony_variant(seeder, store)

    site = seeder.seed("site", name="West", capacity_seats=28)
    move_record(store, "site", site, "active")
    for name, provider, channels, cost, statuses in (
        ("West Primary", "telco-b", 24, 84000, ("active",)),
        ("West Backup", "telco-c", 12, 48000, ("active", "suspended")),
    ):
        trunk = seeder.seed(
            "trunk",
            name=name,
            provider=provider,
            channels=channels,
            monthly_cost=cost,
            site=site["id"],
        )
        for status in statuses:
            move_record(store, "trunk", trunk, status)
    agent = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    queue = seeder.seed("queue", name="West Support", channel="voice")
    move_record(store, "queue", queue, "active")
    for number, owner, statuses in (
        ("4001", {"agent": agent["id"]}, ("assigned",)),
        ("4002", {"queue": queue["id"]}, ("assigned",)),
        ("4003", {}, ()),
    ):
        extension = seeder.seed("extension", number=number, site=site["id"], **owner)
        for status in statuses:
            move_record(store, "extension", extension, status)
    flow = seeder.seed(
        "ivr_flow", name="West Menu", queue=queue["id"], version=4, entry_number="0804"
    )
    for status in ("testing", "live"):
        move_record(store, "ivr_flow", flow, status)
    for name, kind, digit, statuses in (
        ("Welcome", "prompt", "0", ()),
        ("Sales", "transfer", "1", ()),
        ("Support", "menu", "2", ()),
        ("Legacy", "menu", "9", ("retired",)),
    ):
        node = seeder.seed("ivr_node", flow=flow["id"], name=name, kind=kind, digit=digit)
        for status in statuses:
            move_record(store, "ivr_node", node, status)
    disp = seeder.seed("disposition", name="West Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=agent["id"], disposition=disp["id"], talk_seconds=420
    )
    for duration, retention, consent, statuses in (
        (450, "2026-07-14", True, ("reviewed",)),
        (120, "2026-04-14", True, ()),
        (600, "2027-01-14", False, ("reviewed", "legal_hold")),
    ):
        recording = seeder.seed(
            "recording",
            call=call["id"],
            duration_seconds=duration,
            recorded_at="2026-01-14T12:00:00+00:00",
            retention_until=retention,
            consent=consent,
        )
        for status in statuses:
            move_record(store, "recording", recording, status)
    for name, category, days, basis, statuses in (
        ("West Calls", "calls", 270, "contract", ("active",)),
        ("West Legal", "legal", 2920, "statute", ()),
    ):
        policy = seeder.seed(
            "retention_policy", name=name, category=category, retain_days=days, legal_basis=basis
        )
        for status in statuses:
            move_record(store, "retention_policy", policy, status)


def test_trunk_provider_cost_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "trunk_provider_cost_review"),
        "provider trunks active channels monthly_cost cost_per_channel ",
        ("telco-a", 3, 2, 50, 158000, 3160),
        ("telco-b", 2, 1, 34, 124000, 3647),
        ("telco-c", 2, 1, 32, 118000, 3687),
    )


def test_extension_site_mix_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "extension_site_mix_review"),
        "site status extensions agents queues ",
        ("SIT-0001", "assigned", 1, 1, 0),
        ("SIT-0001", "disabled", 1, 0, 1),
        ("SIT-0002", "available", 1, 1, 0),
        ("SIT-0003", "assigned", 1, 1, 0),
        ("SIT-0003", "available", 1, 1, 0),
        ("SIT-0003", "disabled", 1, 0, 1),
        ("SIT-0004", "assigned", 2, 1, 1),
        ("SIT-0004", "available", 1, 1, 0),
    )


def test_ivr_flow_node_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "ivr_flow_node_review"),
        "flow name status version nodes active_nodes ",
        ("IVR-0001", "Main Menu", "live", 3, 3, 2),
        ("IVR-0002", "Sales Menu", "draft", 1, 1, 1),
        ("IVR-0003", "East Menu", "live", 2, 3, 2),
        ("IVR-0004", "West Menu", "live", 4, 4, 3),
    )


def test_ivr_node_type_mix_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "ivr_node_type_mix_review"),
        "kind nodes active flows ",
        ("menu", 4, 1, 3),
        ("prompt", 4, 4, 4),
        ("transfer", 3, 3, 3),
    )


def test_recording_consent_mix_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "recording_consent_mix_review"),
        "consent status recordings duration_seconds earliest_retention ",
        (0, "legal_hold", 2, 1200, "2027-01-14"),
        (0, "stored", 1, 90, "2026-04-14"),
        (1, "deleted", 1, 60, "2025-01-15"),
        (1, "reviewed", 3, 900, "2026-02-01"),
        (1, "stored", 2, 420, "2026-01-10"),
    )


def test_retention_category_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "retention_category_review"),
        "category policies active shortest_days longest_days ",
        ("calls", 4, 3, 90, 365),
        ("legal", 3, 1, 2555, 3650),
    )


def test_trunk_headroom_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "trunk_headroom_review"),
        "site trunks active_channels monthly_cost assigned_extensions headroom ",
        ("SIT-0001", 2, 30, 90000, 1, 29),
        ("SIT-0002", 1, 12, 36000, 0, 12),
        ("SIT-0003", 2, 20, 70000, 1, 19),
        ("SIT-0004", 2, 24, 84000, 2, 22),
    )


def test_extension_assignment_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "extension_assignment_review"),
        "status extensions with_agent with_queue with_site sites ",
        ("assigned", 4, 3, 1, 4, 3),
        ("available", 3, 3, 0, 3, 3),
        ("disabled", 2, 0, 2, 2, 2),
    )


def test_ivr_flow_shape_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "ivr_flow_shape_review"),
        "flow name status version nodes active_nodes kinds transfers ",
        ("IVR-0001", "Main Menu", "live", 3, 3, 2, 3, 1),
        ("IVR-0002", "Sales Menu", "draft", 1, 1, 1, 1, 0),
        ("IVR-0003", "East Menu", "live", 2, 3, 2, 3, 1),
        ("IVR-0004", "West Menu", "live", 4, 4, 3, 3, 1),
    )


def test_ivr_node_kind_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "ivr_node_kind_review"),
        "kind nodes active_nodes flows digits ",
        ("menu", 4, 1, 3, 2),
        ("prompt", 4, 4, 4, 1),
        ("transfer", 3, 3, 3, 1),
    )


def test_recording_retention_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "recording_retention_review", as_of="2026-01-15"),
        "horizon recordings duration_seconds with_consent legal_holds earliest_retention ",
        ("past_retention", 1, 300, 1, 0, "2026-01-10"),
        ("within_30d", 1, 120, 1, 0, "2026-02-01"),
        ("within_year", 5, 1590, 3, 1, "2026-04-14"),
        ("later", 1, 600, 0, 1, "2027-06-01"),
    )


def test_recording_consent_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "recording_consent_review"),
        "status recordings with_consent duration_seconds avg_duration_seconds ",
        ("deleted", 1, 1, 60, 60),
        ("legal_hold", 2, 0, 1200, 600),
        ("reviewed", 3, 3, 900, 300),
        ("stored", 3, 2, 510, 170),
    )


def test_retention_policy_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "retention_policy_review"),
        "category policies active_policies shortest_days longest_days ",
        ("calls", 4, 3, 90, 365),
        ("legal", 3, 1, 2555, 3650),
    )


def test_trunk_provider_review_variant2_exact(store, seeder):
    seed_telephony_variant2(seeder, store)
    expect_rows(
        report_result(store, "trunk_provider_review"),
        "provider trunks active_trunks channels monthly_cost cost_per_channel ",
        ("telco-a", 3, 2, 50, 158000, 3160),
        ("telco-b", 2, 1, 34, 124000, 3647),
        ("telco-c", 2, 1, 32, 118000, 3687),
    )
