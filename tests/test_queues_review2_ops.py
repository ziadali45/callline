"""Second review depth tests for the queues group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_queues_review_ops import seed_queues_review

REPORTS = [
    "queue_channel_priority_review",
    "skill_category_coverage_review",
    "sla_penalty_ceiling_review",
    "disposition_category_review",
    "wrapup_budget_ceiling_review",
    "queue_overflow_target_review",
]


def test_queues_review2_registered(store):
    assert_desk_registered(REPORTS, [], "queues")


def test_queues_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("queue_channel_priority_review", ()),
            ("skill_category_coverage_review", ()),
            ("sla_penalty_ceiling_review", ()),
            ("disposition_category_review", ()),
            ("wrapup_budget_ceiling_review", ()),
            ("queue_overflow_target_review", ()),
        ],
    )


def test_queue_channel_priority_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "queue_channel_priority_review"),
        "channel priority queues active_queues fastest_target slowest_target",
        ("chat", 2, 1, 0, 60, 60),
        ("voice", 1, 1, 1, 20, 20),
        ("voice", 3, 1, 1, 30, 30),
    )


def test_skill_category_coverage_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "skill_category_coverage_review"),
        "category skills active_skills certified_skills queue_links",
        ("language", 1, 0, 1, 2),
        ("product", 1, 0, 0, 1),
    )


def test_sla_penalty_ceiling_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "sla_penalty_ceiling_review"),
        "queue policies active_policies min_answer_pct max_penalty fastest_resolution",
        ("QUE-0001", 2, 1, 90, 2000, 12),
        ("QUE-0002", 1, 1, 80, 500, 48),
    )


def test_disposition_category_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "disposition_category_review"),
        "category dispositions active callback_required sales",
        ("followup", 1, 1, 1, 0),
        ("sale", 2, 2, 1, 2),
    )


def test_wrapup_budget_ceiling_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "wrapup_budget_ceiling_review"),
        "category codes active_codes total_budget_seconds avg_budget_seconds largest_budget",
        ("admin", 2, 2, 180, 90, 120),
        ("legacy", 1, 0, 30, 30, 30),
    )


def test_queue_overflow_target_review_exact(store, seeder):
    seed_queues_review(seeder, store)
    expect_rows(
        report_result(store, "queue_overflow_target_review"),
        "overflow_queue source_queues active_sources",
        ("QUE-0001", 2, 1),
    )
