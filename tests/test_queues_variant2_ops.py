"""Second variant scenario exact tests for the queues group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_queues_variant_ops import seed_queues_variant


def seed_queues_variant2(seeder, store):
    seed_queues_variant(seeder, store)

    social = seeder.seed(
        "queue", name="Social Care", channel="social", priority=2, target_answer_seconds=600
    )
    sms = seeder.seed(
        "queue",
        name="Chat Alerts",
        channel="chat",
        priority=2,
        target_answer_seconds=300,
        overflow_queue=social["id"],
    )
    voice = seeder.seed(
        "queue",
        name="Voice Overflow",
        channel="voice",
        priority=5,
        target_answer_seconds=60,
        overflow_queue=social["id"],
    )
    for queue in (social, sms, voice):
        move_record(store, "queue", queue, "active")
    move_record(store, "queue", voice, "paused")
    skills = []
    for name, category, certified in (
        ("Fraud", "risk", True),
        ("German", "language", False),
        ("Retention", "service", True),
    ):
        skill = seeder.seed("skill", name=name, category=category, certification_required=certified)
        move_record(store, "skill", skill, "active")
        skills.append(skill)
    for queue, skill, level, weight in (
        (social, skills[0], 3, 4),
        (social, skills[1], 2, 2),
        (sms, skills[2], 2, 3),
        (voice, skills[0], 2, 2),
    ):
        seeder.seed(
            "queue_skill", queue=queue["id"], skill=skill["id"], minimum_level=level, weight=weight
        )
    for queue, name, seconds, pct, hours, penalty in (
        (social, "Social Gold", 600, 92, 8, 1800),
        (sms, "SMS Standard", 300, 90, 12, 900),
        (voice, "Voice Overflow", 60, 80, 24, 400),
    ):
        policy = seeder.seed(
            "sla_policy",
            queue=queue["id"],
            name=name,
            answer_within_seconds=seconds,
            answer_pct=pct,
            resolution_hours=hours,
            penalty_per_point=penalty,
        )
        move_record(store, "sla_policy", policy, "active")
    for name, category, callback, sale in (
        ("Fraud Blocked", "risk", True, False),
        ("Saved Customer", "retention", False, True),
        ("Wrong Number", "admin", False, False),
    ):
        seeder.seed(
            "disposition",
            name=name,
            category=category,
            requires_callback=callback,
            counts_as_sale=sale,
        )
    for name, category, seconds in (
        ("Fraud Review", "risk", 240),
        ("Retention Offer", "service", 180),
        ("Admin Close", "admin", 45),
    ):
        seeder.seed("wrapup_code", name=name, category=category, max_seconds=seconds)


def test_queue_channel_priority_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "queue_channel_priority_review"),
        "channel priority queues active_queues fastest_target slowest_target ",
        ("chat", 1, 1, 1, 15, 15),
        ("chat", 2, 2, 1, 60, 300),
        ("email", 4, 1, 0, 3600, 3600),
        ("social", 2, 1, 1, 600, 600),
        ("voice", 1, 1, 1, 20, 20),
        ("voice", 3, 2, 2, 30, 45),
        ("voice", 5, 1, 0, 60, 60),
    )


def test_skill_category_coverage_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "skill_category_coverage_review"),
        "category skills active_skills certified_skills queue_links ",
        ("language", 3, 2, 1, 4),
        ("product", 2, 1, 1, 2),
        ("risk", 1, 1, 1, 2),
        ("service", 1, 1, 1, 1),
    )


def test_sla_penalty_ceiling_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "sla_penalty_ceiling_review"),
        "queue policies active_policies min_answer_pct max_penalty fastest_resolution ",
        ("QUE-0005", 1, 1, 95, 2500, 4),
        ("QUE-0001", 2, 1, 90, 2000, 12),
        ("QUE-0007", 1, 1, 92, 1800, 8),
        ("QUE-0008", 1, 1, 90, 900, 12),
        ("QUE-0002", 1, 1, 80, 500, 48),
        ("QUE-0006", 1, 0, 85, 500, 48),
        ("QUE-0009", 1, 1, 80, 400, 24),
    )


def test_disposition_category_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "disposition_category_review"),
        "category dispositions active callback_required sales ",
        ("admin", 1, 1, 0, 0),
        ("followup", 1, 1, 1, 0),
        ("retention", 1, 1, 0, 1),
        ("risk", 1, 1, 1, 0),
        ("sale", 3, 3, 1, 3),
        ("support", 2, 1, 1, 0),
    )


def test_wrapup_budget_ceiling_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "wrapup_budget_ceiling_review"),
        "category codes active_codes total_budget_seconds avg_budget_seconds largest_budget ",
        ("admin", 3, 3, 225, 75, 120),
        ("billing", 1, 1, 120, 120, 120),
        ("legacy", 1, 0, 30, 30, 30),
        ("risk", 1, 1, 240, 240, 240),
        ("service", 3, 2, 540, 180, 300),
    )


def test_queue_overflow_target_review_variant2_exact(store, seeder):
    seed_queues_variant2(seeder, store)
    expect_rows(
        report_result(store, "queue_overflow_target_review"),
        "overflow_queue source_queues active_sources ",
        ("QUE-0001", 2, 1),
        ("QUE-0004", 2, 1),
        ("QUE-0007", 2, 1),
    )
