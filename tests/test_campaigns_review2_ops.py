"""Second review depth tests for the campaigns group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_campaigns_review_ops import seed_campaigns_review

REPORTS = [
    "campaign_budget_efficiency_review",
    "campaign_list_source_review",
    "lead_priority_attempts_review",
    "lead_attempt_result_mix_review",
    "script_queue_version_review",
    "knowledge_author_review",
]


def test_campaigns_review2_registered(store):
    assert_desk_registered(REPORTS, [], "campaigns")


def test_campaigns_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("campaign_budget_efficiency_review", ()),
            ("campaign_list_source_review", ()),
            ("lead_priority_attempts_review", ()),
            ("lead_attempt_result_mix_review", ()),
            ("script_queue_version_review", ()),
            ("knowledge_author_review", ()),
        ],
    )


def test_campaign_budget_efficiency_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "campaign_budget_efficiency_review"),
        "code name status budget target_conversions budget_per_target starts_on ends_on",
        ("CMP-0001", "Spring Push", "active", 100000, 10, 10000, "2026-03-01", "2026-03-31"),
        ("CMP-0002", "Winback", "draft", 50000, 5, 10000, "2026-02-01", "2026-02-28"),
    )


def test_campaign_list_source_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "campaign_list_source_review"),
        "source lists records in_use first_loaded",
        ("crm", 1, 100, 1, "2026-02-20"),
        ("import", 1, 40, 0, "2026-01-20"),
    )


def test_lead_priority_attempts_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "lead_priority_attempts_review"),
        "priority leads attempts converted do_not_call most_attempts",
        (1, 2, 3, 1, 0, 2),
        (2, 2, 3, 0, 1, 3),
        (3, 1, 4, 1, 0, 4),
    )


def test_lead_attempt_result_mix_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "lead_attempt_result_mix_review"),
        "outcome attempts verified agents leads",
        ("converted", 2, 2, 2, 2),
        ("no_answer", 1, 0, 1, 1),
        ("refused", 1, 0, 1, 1),
    )


def test_script_queue_version_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "script_queue_version_review"),
        "queue scripts active first_version latest_version",
        ("QUE-0001", 2, 1, 1, 2),
    )


def test_knowledge_author_review_exact(store, seeder):
    seed_campaigns_review(seeder, store)
    expect_rows(
        report_result(store, "knowledge_author_review"),
        "author articles published review_due earliest_due",
        ("ann", 2, 1, 0, "2026-01-10"),
        ("bob", 2, 1, 0, "2025-01-01"),
    )
