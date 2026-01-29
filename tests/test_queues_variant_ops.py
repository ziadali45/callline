"""Variant scenario exact tests for the queues group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_queues_review_ops import seed_queues_review


def seed_queues_variant(seeder, store):
    seed_queues_review(seeder, store)

    overflow = seeder.seed(
        "queue", name="Overflow Pool", channel="voice", priority=3, target_answer_seconds=45
    )
    chat = seeder.seed(
        "queue",
        name="Chat Priority",
        channel="chat",
        priority=1,
        target_answer_seconds=15,
        overflow_queue=overflow["id"],
    )
    email = seeder.seed(
        "queue",
        name="Email Backlog",
        channel="email",
        priority=4,
        target_answer_seconds=3600,
        overflow_queue=overflow["id"],
    )
    for queue in (overflow, chat, email):
        move_record(store, "queue", queue, "active")
    move_record(store, "queue", email, "paused")
    skill = seeder.seed("skill", name="Payments", category="product", certification_required=True)
    skill2 = seeder.seed("skill", name="Spanish", category="language", certification_required=False)
    for entry in (skill, skill2):
        move_record(store, "skill", entry, "active")
    seeder.seed("queue_skill", queue=chat["id"], skill=skill["id"], minimum_level=3, weight=5)
    seeder.seed("queue_skill", queue=chat["id"], skill=skill2["id"], minimum_level=2, weight=3)
    link = seeder.seed(
        "queue_skill", queue=email["id"], skill=skill["id"], minimum_level=2, weight=2
    )
    move_record(store, "queue_skill", link, "retired")
    policy = seeder.seed(
        "sla_policy",
        queue=chat["id"],
        name="Chat Gold",
        answer_within_seconds=15,
        answer_pct=95,
        resolution_hours=4,
        penalty_per_point=2500,
    )
    seeder.seed(
        "sla_policy",
        queue=email["id"],
        name="Email Standard",
        answer_within_seconds=3600,
        answer_pct=85,
        resolution_hours=48,
        penalty_per_point=500,
    )
    move_record(store, "sla_policy", policy, "active")
    seeder.seed(
        "disposition",
        name="Payment Taken",
        category="sale",
        requires_callback=False,
        counts_as_sale=True,
    )
    seeder.seed(
        "disposition",
        name="Callback Booked",
        category="support",
        requires_callback=True,
        counts_as_sale=False,
    )
    old = seeder.seed(
        "disposition",
        name="Legacy Code",
        category="support",
        requires_callback=False,
        counts_as_sale=False,
    )
    move_record(store, "disposition", old, "retired")
    seeder.seed("wrapup_code", name="Payment", category="billing", max_seconds=120)
    seeder.seed("wrapup_code", name="Complaint", category="service", max_seconds=300)
    wrap = seeder.seed("wrapup_code", name="Old Wrap", category="service", max_seconds=60)
    move_record(store, "wrapup_code", wrap, "retired")


def test_queue_channel_priority_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "queue_channel_priority_review"),
        "channel priority queues active_queues fastest_target slowest_target ",
        ("chat", 1, 1, 1, 15, 15),
        ("chat", 2, 1, 0, 60, 60),
        ("email", 4, 1, 0, 3600, 3600),
        ("voice", 1, 1, 1, 20, 20),
        ("voice", 3, 2, 2, 30, 45),
    )


def test_skill_category_coverage_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "skill_category_coverage_review"),
        "category skills active_skills certified_skills queue_links ",
        ("language", 2, 1, 1, 3),
        ("product", 2, 1, 1, 2),
    )


def test_sla_penalty_ceiling_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "sla_penalty_ceiling_review"),
        "queue policies active_policies min_answer_pct max_penalty fastest_resolution ",
        ("QUE-0005", 1, 1, 95, 2500, 4),
        ("QUE-0001", 2, 1, 90, 2000, 12),
        ("QUE-0002", 1, 1, 80, 500, 48),
        ("QUE-0006", 1, 0, 85, 500, 48),
    )


def test_disposition_category_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "disposition_category_review"),
        "category dispositions active callback_required sales ",
        ("followup", 1, 1, 1, 0),
        ("sale", 3, 3, 1, 3),
        ("support", 2, 1, 1, 0),
    )


def test_wrapup_budget_ceiling_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "wrapup_budget_ceiling_review"),
        "category codes active_codes total_budget_seconds avg_budget_seconds largest_budget ",
        ("admin", 2, 2, 180, 90, 120),
        ("billing", 1, 1, 120, 120, 120),
        ("legacy", 1, 0, 30, 30, 30),
        ("service", 2, 1, 360, 180, 300),
    )


def test_queue_overflow_target_review_variant_exact(store, seeder):
    seed_queues_variant(seeder, store)
    expect_rows(
        report_result(store, "queue_overflow_target_review"),
        "overflow_queue source_queues active_sources ",
        ("QUE-0001", 2, 1),
        ("QUE-0004", 2, 1),
    )
