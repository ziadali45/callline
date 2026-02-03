"""Variant scenario exact tests for the interactions group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_interactions_review_ops import seed_interactions_review


def seed_interactions_variant(seeder, store):
    seed_interactions_review(seeder, store)

    queue = seeder.seed("queue", name="Evening Support", channel="voice")
    move_record(store, "queue", queue, "active")
    cara = seeder.seed("agent", name="Cara", email="cara@example.test", employee_no="E-CARA")
    dan = seeder.seed("agent", name="Dan", email="dan@example.test", employee_no="E-DAN")
    for agent in (cara, dan):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    disp = seeder.seed("disposition", name="Payment Taken", category="sale", counts_as_sale=True)
    call = seeder.seed(
        "call",
        queue=queue["id"],
        agent=cara["id"],
        disposition=disp["id"],
        wait_seconds=15,
        talk_seconds=420,
        wrapup_seconds=45,
        started_at="2026-01-15T14:00:00+00:00",
    )
    call2 = seeder.seed(
        "call",
        queue=queue["id"],
        agent=dan["id"],
        disposition=disp["id"],
        wait_seconds=60,
        talk_seconds=0,
        wrapup_seconds=0,
        started_at="2026-01-15T15:00:00+00:00",
    )
    for status in ("ringing", "answered", "completed"):
        move_record(store, "call", call, status)
    move_record(store, "call", call2, "ringing")
    move_record(store, "call", call2, "abandoned")
    interaction = seeder.seed(
        "interaction",
        queue=queue["id"],
        agent=cara["id"],
        channel="chat",
        customer_ref="cust-9",
        first_response_seconds=25,
        resolved=True,
        started_at="2026-01-15T14:05:00+00:00",
    )
    move_record(store, "interaction", interaction, "pending")
    move_record(store, "interaction", interaction, "resolved")
    seeder.seed(
        "interaction",
        queue=queue["id"],
        agent=dan["id"],
        channel="email",
        customer_ref="cust-10",
        first_response_seconds=1800,
        started_at="2026-01-15T09:00:00+00:00",
    )
    callback = seeder.seed(
        "callback",
        queue=queue["id"],
        agent=cara["id"],
        due_at="2026-01-16T10:00:00+00:00",
        attempts=1,
    )
    move_record(store, "callback", callback, "due")
    seeder.seed(
        "callback",
        queue=queue["id"],
        agent=dan["id"],
        due_at="2026-01-17T10:00:00+00:00",
        attempts=0,
    )
    ticket = seeder.seed(
        "ticket",
        queue=queue["id"],
        agent=cara["id"],
        subject="Payment failed",
        priority="urgent",
        opened_at="2026-01-15T14:10:00+00:00",
        due_at="2026-01-16T14:10:00+00:00",
        customer_ref="cust-9",
    )
    move_record(store, "ticket", ticket, "assigned")
    move_record(store, "ticket", ticket, "in_progress")
    seeder.seed(
        "ticket",
        queue=queue["id"],
        agent=dan["id"],
        subject="Address change",
        priority="normal",
        opened_at="2026-01-15T11:00:00+00:00",
        due_at="2026-01-20T11:00:00+00:00",
        customer_ref="cust-10",
    )
    escalation = seeder.seed(
        "escalation",
        ticket=ticket["id"],
        raised_by=cara["id"],
        level=2,
        reason="payment risk",
        raised_at="2026-01-15T14:30:00+00:00",
    )
    move_record(store, "escalation", escalation, "acknowledged")
    for score in (5, 5, 4):
        seeder.seed(
            "survey_response",
            call=call["id"],
            agent=cara["id"],
            score=score,
            received_at="2026-01-15T16:00:00+00:00",
        )
    seeder.seed(
        "survey_response",
        call=call["id"],
        agent=dan["id"],
        score=2,
        received_at="2026-01-15T16:05:00+00:00",
    )


def test_call_disposition_mix_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "call_disposition_mix_review"),
        "category calls completed abandoned talk_seconds ",
        ("sale", 5, 3, 2, 840),
    )


def test_interaction_agent_load_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "interaction_agent_load_review"),
        "agent interactions resolved response_seconds channels ",
        ("AGT-0001", 2, 2, 3630, 2),
        ("AGT-0002", 1, 0, 90, 1),
        ("AGT-0003", 1, 1, 25, 1),
        ("AGT-0004", 1, 0, 1800, 1),
    )


def test_callback_agent_backlog_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "callback_agent_backlog_review"),
        "agent callbacks due attempts earliest_due ",
        ("AGT-0001", 2, 1, 3, "2026-01-14T09:00:00+00:00"),
        ("AGT-0003", 1, 1, 1, "2026-01-16T10:00:00+00:00"),
        ("AGT-0002", 2, 0, 5, "2026-01-15T12:00:00+00:00"),
        ("AGT-0004", 1, 0, 0, "2026-01-17T10:00:00+00:00"),
    )


def test_ticket_agent_queue_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "ticket_agent_queue_review"),
        "agent queue tickets open_tickets urgent ",
        ("AGT-0001", "QUE-0001", 1, 1, 1),
        ("AGT-0002", "QUE-0001", 1, 1, 0),
        ("AGT-0003", "QUE-0003", 1, 1, 1),
        ("AGT-0004", "QUE-0003", 1, 1, 0),
        ("AGT-0001", "QUE-0002", 1, 0, 1),
    )


def test_escalation_agent_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "escalation_agent_review"),
        "agent escalations acknowledged highest_level first_raised ",
        ("AGT-0001", 2, 1, 2, "2026-01-12T10:00:00+00:00"),
        ("AGT-0002", 1, 0, 2, "2026-01-13T10:00:00+00:00"),
        ("AGT-0003", 1, 1, 2, "2026-01-15T14:30:00+00:00"),
    )


def test_survey_agent_score_review_variant_exact(store, seeder):
    seed_interactions_variant(seeder, store)
    expect_rows(
        report_result(store, "survey_agent_score_review"),
        "agent responses score_total avg_score_x100 promoters detractors ",
        ("AGT-0003", 3, 14, 466, 3, 0),
        ("AGT-0001", 3, 11, 366, 2, 1),
        ("AGT-0002", 1, 3, 300, 0, 0),
        ("AGT-0004", 1, 2, 200, 0, 1),
    )
