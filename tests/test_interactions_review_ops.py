"""Review depth tests for the interactions group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "call_handle_time_review",
    "call_outcome_mix_review",
    "interaction_channel_review",
    "callback_backlog_review",
    "ticket_priority_backlog_review",
    "escalation_level_review",
    "survey_score_review",
    "agent_interaction_load_review",
]


def test_interactions_review_registered(store):
    assert_desk_registered(REPORTS, [], "interactions")


def test_interactions_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("call_handle_time_review", ()),
            ("call_outcome_mix_review", ()),
            ("interaction_channel_review", ()),
            ("callback_backlog_review", ("--as-of", "2026-01-15")),
            ("ticket_priority_backlog_review", ("--as-of", "2026-01-15")),
            ("escalation_level_review", ()),
            ("survey_score_review", ()),
            ("agent_interaction_load_review", ()),
        ],
    )


def seed_interactions_review(seeder, store):

    support = seeder.seed("queue", name="Support", channel="voice")
    sales = seeder.seed("queue", name="Sales", channel="voice")
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    sold = seeder.seed("disposition", name="Sold", category="sale")
    c1 = seeder.seed(
        "call",
        queue=support["id"],
        agent=ann["id"],
        disposition=sold["id"],
        wait_seconds=10,
        talk_seconds=300,
        wrapup_seconds=30,
        started_at="2026-01-15T09:00:00+00:00",
    )
    c2 = seeder.seed(
        "call",
        queue=support["id"],
        agent=bob["id"],
        disposition=sold["id"],
        wait_seconds=50,
        talk_seconds=120,
        wrapup_seconds=60,
        started_at="2026-01-15T10:00:00+00:00",
    )
    c3 = seeder.seed(
        "call",
        queue=sales["id"],
        agent=ann["id"],
        disposition=sold["id"],
        wait_seconds=90,
        talk_seconds=0,
        wrapup_seconds=0,
        started_at="2026-01-15T11:00:00+00:00",
    )
    for call in (c1, c2):
        move_record(store, "call", call, "ringing")
        move_record(store, "call", call, "answered")
        move_record(store, "call", call, "completed")
    move_record(store, "call", c3, "ringing")
    move_record(store, "call", c3, "abandoned")
    i1 = seeder.seed(
        "interaction",
        queue=support["id"],
        agent=ann["id"],
        channel="chat",
        first_response_seconds=30,
        resolved=True,
        started_at="2026-01-15T09:05:00+00:00",
    )
    seeder.seed(
        "interaction",
        queue=support["id"],
        agent=bob["id"],
        channel="chat",
        first_response_seconds=90,
        started_at="2026-01-15T09:10:00+00:00",
    )
    i3 = seeder.seed(
        "interaction",
        queue=sales["id"],
        agent=ann["id"],
        channel="email",
        first_response_seconds=3600,
        resolved=True,
        started_at="2026-01-14T09:00:00+00:00",
    )
    move_record(store, "interaction", i1, "pending")
    move_record(store, "interaction", i1, "resolved")
    move_record(store, "interaction", i3, "pending")
    move_record(store, "interaction", i3, "resolved")
    move_record(store, "interaction", i3, "closed")
    b1 = seeder.seed(
        "callback",
        queue=support["id"],
        agent=ann["id"],
        due_at="2026-01-14T09:00:00+00:00",
        attempts=2,
    )
    seeder.seed(
        "callback",
        queue=support["id"],
        agent=bob["id"],
        due_at="2026-01-15T12:00:00+00:00",
        attempts=0,
    )
    seeder.seed(
        "callback",
        queue=sales["id"],
        agent=ann["id"],
        due_at="2026-01-20T09:00:00+00:00",
        attempts=1,
    )
    b4 = seeder.seed(
        "callback",
        queue=sales["id"],
        agent=bob["id"],
        due_at="2026-02-01T09:00:00+00:00",
        attempts=5,
    )
    move_record(store, "callback", b1, "due")
    move_record(store, "callback", b4, "due")
    move_record(store, "callback", b4, "completed")
    t1 = seeder.seed(
        "ticket",
        queue=support["id"],
        agent=ann["id"],
        priority="urgent",
        opened_at="2026-01-10T09:00:00+00:00",
        due_at="2026-01-12T09:00:00+00:00",
    )
    t2 = seeder.seed(
        "ticket",
        queue=support["id"],
        agent=bob["id"],
        priority="normal",
        opened_at="2026-01-14T09:00:00+00:00",
        due_at="2026-01-20T09:00:00+00:00",
    )
    t3 = seeder.seed(
        "ticket",
        queue=sales["id"],
        agent=ann["id"],
        priority="urgent",
        opened_at="2026-01-09T09:00:00+00:00",
        due_at="2026-01-11T09:00:00+00:00",
    )
    move_record(store, "ticket", t1, "assigned")
    move_record(store, "ticket", t3, "assigned")
    move_record(store, "ticket", t3, "in_progress")
    move_record(store, "ticket", t3, "waiting")
    move_record(store, "ticket", t3, "resolved")
    e1 = seeder.seed(
        "escalation",
        ticket=t1["id"],
        raised_by=ann["id"],
        level=2,
        raised_at="2026-01-12T10:00:00+00:00",
    )
    seeder.seed(
        "escalation",
        ticket=t1["id"],
        raised_by=bob["id"],
        level=2,
        raised_at="2026-01-13T10:00:00+00:00",
    )
    seeder.seed(
        "escalation",
        ticket=t2["id"],
        raised_by=ann["id"],
        level=1,
        raised_at="2026-01-14T10:00:00+00:00",
    )
    move_record(store, "escalation", e1, "acknowledged")
    for score in (5, 4, 2):
        seeder.seed(
            "survey_response",
            call=c1["id"],
            agent=ann["id"],
            score=score,
            received_at="2026-01-15T12:00:00+00:00",
        )
    seeder.seed(
        "survey_response",
        call=c2["id"],
        agent=bob["id"],
        score=3,
        received_at="2026-01-15T13:00:00+00:00",
    )


def test_call_handle_time_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "call_handle_time_review"),
        "queue completed_calls wait_seconds talk_seconds wrapup_seconds "
        "handle_seconds avg_handle_seconds ",
        ("QUE-0001", 2, 60, 420, 90, 570, 285),
    )


def test_call_outcome_mix_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "call_outcome_mix_review"),
        "queue status calls agents talk_seconds longest_wait ",
        ("QUE-0001", "completed", 2, 2, 420, 50),
        ("QUE-0002", "abandoned", 1, 1, 0, 90),
    )


def test_interaction_channel_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "interaction_channel_review"),
        "channel interactions resolved flagged_resolved response_seconds "
        "avg_response_seconds slowest_response ",
        ("chat", 2, 1, 1, 120, 60, 90),
        ("email", 1, 1, 1, 3600, 3600, 3600),
    )


def test_callback_backlog_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "callback_backlog_review", as_of="2026-01-15"),
        "horizon callbacks attempts most_attempts earliest_due ",
        ("overdue", 1, 2, 2, "2026-01-14T09:00:00+00:00"),
        ("today", 1, 0, 0, "2026-01-15T12:00:00+00:00"),
        ("within_week", 1, 1, 1, "2026-01-20T09:00:00+00:00"),
    )


def test_ticket_priority_backlog_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "ticket_priority_backlog_review", as_of="2026-01-15"),
        "priority tickets overdue queues agents earliest_due ",
        ("urgent", 1, 1, 1, 1, "2026-01-12T09:00:00+00:00"),
        ("normal", 1, 0, 1, 1, "2026-01-20T09:00:00+00:00"),
    )


def test_escalation_level_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "escalation_level_review"),
        "level status escalations tickets raisers first_raised ",
        (1, "raised", 1, 1, 1, "2026-01-14T10:00:00+00:00"),
        (2, "acknowledged", 1, 1, 1, "2026-01-12T10:00:00+00:00"),
        (2, "raised", 1, 1, 1, "2026-01-13T10:00:00+00:00"),
    )


def test_survey_score_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "survey_score_review"),
        "agent responses score_total avg_score_x100 promoters detractors lowest_score ",
        ("AGT-0001", 3, 11, 366, 2, 1, 2),
        ("AGT-0002", 1, 3, 300, 0, 0, 3),
    )


def test_agent_interaction_load_review_exact(store, seeder):
    seed_interactions_review(seeder, store)
    expect_rows(
        report_result(store, "agent_interaction_load_review"),
        "agent name completed_calls talk_seconds open_tickets pending_callbacks open_interactions ",
        ("AGT-0001", "Ann", 1, 300, 1, 2, 0),
        ("AGT-0002", "Bob", 1, 120, 1, 1, 1),
    )
