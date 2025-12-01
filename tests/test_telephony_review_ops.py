"""Review depth tests for the telephony group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "trunk_headroom_review",
    "extension_assignment_review",
    "ivr_flow_shape_review",
    "ivr_node_kind_review",
    "recording_retention_review",
    "recording_consent_review",
    "retention_policy_review",
    "trunk_provider_review",
]


def test_telephony_review_registered(store):
    assert_desk_registered(REPORTS, [], "telephony")


def test_telephony_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("trunk_headroom_review", ()),
            ("extension_assignment_review", ()),
            ("ivr_flow_shape_review", ()),
            ("ivr_node_kind_review", ()),
            ("recording_retention_review", ("--as-of", "2026-01-15")),
            ("recording_consent_review", ()),
            ("retention_policy_review", ()),
            ("trunk_provider_review", ()),
        ],
    )


def seed_telephony_review(seeder, store):

    north = seeder.seed("site", name="North", capacity_seats=50)
    south = seeder.seed("site", name="South", capacity_seats=20)
    t1 = seeder.seed(
        "trunk",
        name="North Primary",
        provider="telco-a",
        channels=30,
        monthly_cost=90000,
        site=north["id"],
    )
    t2 = seeder.seed(
        "trunk",
        name="North Backup",
        provider="telco-b",
        channels=10,
        monthly_cost=40000,
        site=north["id"],
    )
    t3 = seeder.seed(
        "trunk",
        name="South Primary",
        provider="telco-a",
        channels=12,
        monthly_cost=36000,
        site=south["id"],
    )
    for trunk in (t1, t3):
        move_record(store, "trunk", trunk, "active")
    move_record(store, "trunk", t2, "active")
    move_record(store, "trunk", t2, "suspended")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    queue = seeder.seed("queue", name="Support", channel="voice")
    e1 = seeder.seed("extension", number="1001", agent=ann["id"], site=north["id"])
    e2 = seeder.seed("extension", number="1002", queue=queue["id"], site=north["id"])
    seeder.seed("extension", number="2001", agent=ann["id"], site=south["id"])
    move_record(store, "extension", e1, "assigned")
    move_record(store, "extension", e2, "assigned")
    move_record(store, "extension", e2, "disabled")
    flow = seeder.seed(
        "ivr_flow", name="Main Menu", queue=queue["id"], version=3, entry_number="0800"
    )
    flow2 = seeder.seed(
        "ivr_flow", name="Sales Menu", queue=queue["id"], version=1, entry_number="0801"
    )
    move_record(store, "ivr_flow", flow, "testing")
    move_record(store, "ivr_flow", flow, "live")
    seeder.seed("ivr_node", flow=flow["id"], name="Welcome", kind="prompt", digit="0")
    seeder.seed("ivr_node", flow=flow["id"], name="Sales", kind="transfer", digit="1")
    n3 = seeder.seed("ivr_node", flow=flow["id"], name="Old", kind="menu", digit="2")
    seeder.seed("ivr_node", flow=flow2["id"], name="Welcome", kind="prompt", digit="0")
    move_record(store, "ivr_node", n3, "retired")
    disp = seeder.seed("disposition", name="Resolved", category="support")
    call = seeder.seed(
        "call", queue=queue["id"], agent=ann["id"], disposition=disp["id"], talk_seconds=240
    )
    seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=300,
        recorded_at="2025-01-15T10:00:00+00:00",
        retention_until="2026-01-10",
        consent=True,
    )
    r2 = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=120,
        recorded_at="2026-01-14T10:00:00+00:00",
        retention_until="2026-02-01",
        consent=True,
    )
    r3 = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=600,
        recorded_at="2026-01-14T11:00:00+00:00",
        retention_until="2027-06-01",
        consent=False,
    )
    r4 = seeder.seed(
        "recording",
        call=call["id"],
        duration_seconds=60,
        recorded_at="2024-01-15T10:00:00+00:00",
        retention_until="2025-01-15",
        consent=True,
    )
    move_record(store, "recording", r2, "reviewed")
    move_record(store, "recording", r3, "reviewed")
    move_record(store, "recording", r3, "legal_hold")
    move_record(store, "recording", r4, "reviewed")
    move_record(store, "recording", r4, "deleted")
    p1 = seeder.seed(
        "retention_policy",
        name="Calls Standard",
        category="calls",
        retain_days=365,
        legal_basis="contract",
    )
    seeder.seed(
        "retention_policy",
        name="Calls Short",
        category="calls",
        retain_days=90,
        legal_basis="consent",
    )
    p3 = seeder.seed(
        "retention_policy", name="Legal", category="legal", retain_days=2555, legal_basis="statute"
    )
    move_record(store, "retention_policy", p1, "active")
    move_record(store, "retention_policy", p3, "active")


def test_trunk_headroom_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "trunk_headroom_review"),
        "site trunks active_channels monthly_cost assigned_extensions headroom ",
        ("SIT-0001", 2, 30, 90000, 1, 29),
        ("SIT-0002", 1, 12, 36000, 0, 12),
    )


def test_extension_assignment_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "extension_assignment_review"),
        "status extensions with_agent with_queue with_site sites ",
        ("assigned", 1, 1, 0, 1, 1),
        ("available", 1, 1, 0, 1, 1),
        ("disabled", 1, 0, 1, 1, 1),
    )


def test_ivr_flow_shape_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "ivr_flow_shape_review"),
        "flow name status version nodes active_nodes kinds transfers ",
        ("IVR-0001", "Main Menu", "live", 3, 3, 2, 3, 1),
        ("IVR-0002", "Sales Menu", "draft", 1, 1, 1, 1, 0),
    )


def test_ivr_node_kind_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "ivr_node_kind_review"),
        "kind nodes active_nodes flows digits ",
        ("menu", 1, 0, 1, 1),
        ("prompt", 2, 2, 2, 1),
        ("transfer", 1, 1, 1, 1),
    )


def test_recording_retention_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "recording_retention_review", as_of="2026-01-15"),
        "horizon recordings duration_seconds with_consent legal_holds earliest_retention ",
        ("past_retention", 1, 300, 1, 0, "2026-01-10"),
        ("within_30d", 1, 120, 1, 0, "2026-02-01"),
        ("later", 1, 600, 0, 1, "2027-06-01"),
    )


def test_recording_consent_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "recording_consent_review"),
        "status recordings with_consent duration_seconds avg_duration_seconds ",
        ("deleted", 1, 1, 60, 60),
        ("legal_hold", 1, 0, 600, 600),
        ("reviewed", 1, 1, 120, 120),
        ("stored", 1, 1, 300, 300),
    )


def test_retention_policy_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "retention_policy_review"),
        "category policies active_policies shortest_days longest_days ",
        ("calls", 2, 1, 90, 365),
        ("legal", 1, 1, 2555, 2555),
    )


def test_trunk_provider_review_exact(store, seeder):
    seed_telephony_review(seeder, store)
    expect_rows(
        report_result(store, "trunk_provider_review"),
        "provider trunks active_trunks channels monthly_cost cost_per_channel ",
        ("telco-a", 2, 2, 42, 126000, 3000),
        ("telco-b", 1, 0, 10, 40000, 4000),
    )
