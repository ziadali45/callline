"""Review depth tests for the queues group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "queue_skill_coverage_review",
    "sla_policy_tightness_review",
    "queue_channel_load_review",
    "disposition_outcome_review",
    "wrapup_code_budget_review",
    "skill_certification_gap_review",
    "queue_overflow_chain_review",
    "sla_penalty_exposure_review",
]


def test_queues_review_registered(store):
    assert_desk_registered(REPORTS, [], "queues")


def test_queues_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("queue_skill_coverage_review", ()),
            ("sla_policy_tightness_review", ()),
            ("queue_channel_load_review", ()),
            ("disposition_outcome_review", ()),
            ("wrapup_code_budget_review", ()),
            ("skill_certification_gap_review", ()),
            ("queue_overflow_chain_review", ()),
            ("sla_penalty_exposure_review", ()),
        ],
    )


def seed_queues_review(seeder, store):

    support = seeder.seed(
        "queue", name="Support", channel="voice", priority=1, target_answer_seconds=20
    )
    sales = seeder.seed(
        "queue",
        name="Sales",
        channel="voice",
        priority=3,
        target_answer_seconds=30,
        overflow_queue=support["id"],
    )
    seeder.seed(
        "queue",
        name="Chat",
        channel="chat",
        priority=2,
        target_answer_seconds=60,
        overflow_queue=support["id"],
    )
    move_record(store, "queue", support, "active")
    move_record(store, "queue", sales, "active")
    english = seeder.seed("skill", name="English", category="language", certification_required=True)
    billing = seeder.seed("skill", name="Billing", category="product")
    seeder.seed("queue_skill", queue=support["id"], skill=english["id"], minimum_level=3, weight=2)
    seeder.seed("queue_skill", queue=support["id"], skill=billing["id"], minimum_level=4, weight=3)
    seeder.seed("queue_skill", queue=sales["id"], skill=english["id"], minimum_level=2, weight=1)
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    seeder.seed("agent_skill", agent=ann["id"], skill=english["id"], level=5)
    seeder.seed("agent_skill", agent=ann["id"], skill=billing["id"], level=3)
    seeder.seed("agent_skill", agent=bob["id"], skill=english["id"], level=2)
    expired = seeder.seed("agent_skill", agent=bob["id"], skill=billing["id"], level=5)
    move_record(store, "agent_skill", expired, "expired")
    p1 = seeder.seed(
        "sla_policy",
        queue=support["id"],
        answer_within_seconds=20,
        answer_pct=90,
        resolution_hours=24,
        penalty_per_point=1000,
    )
    seeder.seed(
        "sla_policy",
        queue=support["id"],
        answer_within_seconds=10,
        answer_pct=95,
        resolution_hours=12,
        penalty_per_point=2000,
    )
    p3 = seeder.seed(
        "sla_policy",
        queue=sales["id"],
        answer_within_seconds=45,
        answer_pct=80,
        resolution_hours=48,
        penalty_per_point=500,
    )
    move_record(store, "sla_policy", p1, "active")
    move_record(store, "sla_policy", p3, "active")
    sold = seeder.seed("disposition", name="Sold", category="sale", counts_as_sale=True)
    seeder.seed("disposition", name="Callback", category="followup", requires_callback=True)
    seeder.seed(
        "disposition", name="Upsell", category="sale", counts_as_sale=True, requires_callback=True
    )
    call1 = seeder.seed(
        "call", queue=sales["id"], agent=ann["id"], disposition=sold["id"], talk_seconds=300
    )
    call2 = seeder.seed(
        "call", queue=sales["id"], agent=bob["id"], disposition=sold["id"], talk_seconds=120
    )
    seeder.seed(
        "call", queue=support["id"], agent=ann["id"], disposition=sold["id"], talk_seconds=999
    )
    for call in (call1, call2):
        move_record(store, "call", call, "ringing")
        move_record(store, "call", call, "answered")
        move_record(store, "call", call, "completed")
    seeder.seed("wrapup_code", name="Notes", category="admin", max_seconds=60)
    seeder.seed("wrapup_code", name="Order", category="admin", max_seconds=120)
    old = seeder.seed("wrapup_code", name="Legacy", category="legacy", max_seconds=30)
    move_record(store, "wrapup_code", old, "retired")


def test_queue_skill_coverage_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "queue_skill_coverage_review"),
        "queue name status required_skills highest_minimum total_weight qualified_agents ",
        ("QUE-0001", "Support", "active", 2, 4, 5, 1),
        ("QUE-0002", "Sales", "active", 1, 2, 1, 2),
        ("QUE-0003", "Chat", "planned", 0, 0, 0, 0),
    )


def test_sla_policy_tightness_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "sla_policy_tightness_review"),
        "queue policies active_policies tightest_answer_seconds "
        "highest_answer_pct tightest_resolution_hours highest_penalty ",
        ("QUE-0001", 2, 1, 20, 90, 24, 1000),
        ("QUE-0002", 1, 1, 45, 80, 48, 500),
        ("QUE-0003", 0, 0, None, None, None, None),
    )


def test_queue_channel_load_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "queue_channel_load_review"),
        "channel queues active_queues priority_total fastest_target slowest_target overflow_links ",
        ("chat", 1, 0, 2, 60, 60, 1),
        ("voice", 2, 2, 4, 20, 30, 1),
    )


def test_disposition_outcome_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "disposition_outcome_review"),
        "category dispositions callback_required sale_counted calls completed_calls talk_seconds ",
        ("followup", 1, 1, 0, 0, 0, 0),
        ("sale", 2, 1, 2, 3, 2, 420),
    )


def test_wrapup_code_budget_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "wrapup_code_budget_review"),
        "category codes active_codes budget_seconds longest_budget shortest_budget ",
        ("admin", 2, 2, 180, 120, 60),
        ("legacy", 1, 0, 30, 30, 30),
    )


def test_skill_certification_gap_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "skill_certification_gap_review"),
        "skill name category certification_required queue_links active_agents "
        "expired_agents highest_level ",
        ("SKL-0001", "English", "language", 1, 2, 2, 0, 5),
        ("SKL-0002", "Billing", "product", 0, 1, 1, 1, 3),
    )


def test_queue_overflow_chain_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "queue_overflow_chain_review"),
        "queue overflow_queue channel overflow_channel priority "
        "overflow_priority priority_gap same_channel ",
        ("QUE-0002", "QUE-0001", "voice", "voice", 3, 1, -2, 1),
        ("QUE-0003", "QUE-0001", "chat", "voice", 2, 1, -1, 0),
    )


def test_sla_penalty_exposure_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "sla_penalty_exposure_review"),
        "queue target_seconds policy_seconds target_gap answer_pct penalty_per_point max_penalty ",
        ("QUE-0001", 20, 20, 0, 90, 1000, 10000),
        ("QUE-0002", 30, 45, -15, 80, 500, 10000),
    )
