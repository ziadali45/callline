"""Second review depth tests for the interactions group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_interactions_review_ops import seed_interactions_review

REPORTS = [
    "call_disposition_mix_review",
    "interaction_agent_load_review",
    "callback_agent_backlog_review",
    "ticket_agent_queue_review",
    "escalation_agent_review",
    "survey_agent_score_review",
]


def test_interactions_review2_registered(store):
    assert_desk_registered(REPORTS, [], "interactions")


def test_interactions_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("call_disposition_mix_review", ()),
            ("interaction_agent_load_review", ()),
            ("callback_agent_backlog_review", ()),
            ("ticket_agent_queue_review", ()),
            ("escalation_agent_review", ()),
            ("survey_agent_score_review", ()),
        ],
    )


def test_call_disposition_mix_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "call_disposition_mix_review"),
        "category calls completed abandoned talk_seconds",
        ("sale", 3, 2, 1, 420),
    )


def test_interaction_agent_load_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "interaction_agent_load_review"),
        "agent interactions resolved response_seconds channels",
        ("AGT-0001", 2, 2, 3630, 2),
        ("AGT-0002", 1, 0, 90, 1),
    )


def test_callback_agent_backlog_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "callback_agent_backlog_review"),
        "agent callbacks due attempts earliest_due",
        ("AGT-0001", 2, 1, 3, "2026-01-14T09:00:00+00:00"),
        ("AGT-0002", 2, 0, 5, "2026-01-15T12:00:00+00:00"),
    )


def test_ticket_agent_queue_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "ticket_agent_queue_review"),
        "agent queue tickets open_tickets urgent",
        ("AGT-0001", "QUE-0001", 1, 1, 1),
        ("AGT-0002", "QUE-0001", 1, 1, 0),
        ("AGT-0001", "QUE-0002", 1, 0, 1),
    )


def test_escalation_agent_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "escalation_agent_review"),
        "agent escalations acknowledged highest_level first_raised",
        ("AGT-0001", 2, 1, 2, "2026-01-12T10:00:00+00:00"),
        ("AGT-0002", 1, 0, 2, "2026-01-13T10:00:00+00:00"),
    )


def test_survey_agent_score_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "survey_agent_score_review"),
        "agent responses score_total avg_score_x100 promoters detractors",
        ("AGT-0001", 3, 11, 366, 2, 1),
        ("AGT-0002", 1, 3, 300, 0, 0),
    )
