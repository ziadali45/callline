"""Second variant scenario exact tests for the interactions group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_interactions_variant_ops import seed_interactions_variant


def seed_interactions_variant2(seeder, store):
    seed_interactions_variant(seeder, store)

    queue = seeder.seed("queue", name="Night Support", channel="voice")
    move_record(store, "queue", queue, "active")
    fay = seeder.seed("agent", name="Fay", email="fay@example.test", employee_no="E-FAY")
    gil = seeder.seed("agent", name="Gil", email="gil@example.test", employee_no="E-GIL")
    for agent in (fay, gil):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    disp = seeder.seed("disposition", name="Fraud Blocked", category="risk")
    calls = []
    for agent, wait, talk, wrapup, statuses in (
        (fay, 20, 540, 60, ("ringing", "answered", "completed")),
        (gil, 35, 300, 40, ("ringing", "answered", "completed")),
        (fay, 90, 0, 0, ("ringing", "abandoned")),
    ):
        call = seeder.seed(
            "call",
            queue=queue["id"],
            agent=agent["id"],
            disposition=disp["id"],
            wait_seconds=wait,
            talk_seconds=talk,
            wrapup_seconds=wrapup,
            started_at="2026-01-15T22:00:00+00:00",
        )
        for status in statuses:
            move_record(store, "call", call, status)
        calls.append(call)
    for agent, channel, customer, response, statuses in (
        (fay, "chat", "cust-20", 20, ("pending", "resolved", "closed")),
        (gil, "sms", "cust-21", 120, ("pending",)),
        (fay, "email", "cust-22", 2400, ()),
    ):
        interaction = seeder.seed(
            "interaction",
            queue=queue["id"],
            agent=agent["id"],
            channel=channel,
            customer_ref=customer,
            first_response_seconds=response,
            started_at="2026-01-15T22:05:00+00:00",
        )
        for status in statuses:
            move_record(store, "interaction", interaction, status)
    for agent, due, attempts, statuses in (
        (fay, "2026-01-16T09:00:00+00:00", 2, ("due",)),
        (gil, "2026-01-16T11:00:00+00:00", 0, ()),
        (fay, "2026-01-17T09:00:00+00:00", 1, ("due", "completed")),
    ):
        callback = seeder.seed(
            "callback", queue=queue["id"], agent=agent["id"], due_at=due, attempts=attempts
        )
        for status in statuses:
            move_record(store, "callback", callback, status)
    tickets = []
    for agent, subject, priority, customer, statuses in (
        (fay, "Fraud alert", "urgent", "cust-20", ("assigned", "in_progress")),
        (gil, "Card blocked", "high", "cust-21", ("assigned",)),
        (
            fay,
            "Statement query",
            "normal",
            "cust-22",
            ("assigned", "in_progress", "waiting", "resolved"),
        ),
    ):
        ticket = seeder.seed(
            "ticket",
            queue=queue["id"],
            agent=agent["id"],
            subject=subject,
            priority=priority,
            opened_at="2026-01-15T22:10:00+00:00",
            due_at="2026-01-17T22:10:00+00:00",
            customer_ref=customer,
        )
        for status in statuses:
            move_record(store, "ticket", ticket, status)
        tickets.append(ticket)
    escalation = seeder.seed(
        "escalation",
        ticket=tickets[0]["id"],
        raised_by=fay["id"],
        level=3,
        reason="fraud risk",
        raised_at="2026-01-15T22:30:00+00:00",
    )
    move_record(store, "escalation", escalation, "acknowledged")
    seeder.seed(
        "escalation",
        ticket=tickets[1]["id"],
        raised_by=gil["id"],
        level=1,
        reason="card issue",
        raised_at="2026-01-15T23:00:00+00:00",
    )
    for agent, score in ((fay, 5), (fay, 4), (gil, 3), (gil, 1)):
        seeder.seed(
            "survey_response",
            call=calls[0]["id"],
            agent=agent["id"],
            score=score,
            received_at="2026-01-16T08:00:00+00:00",
        )


def test_call_disposition_mix_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "call_disposition_mix_review"),
        "category calls completed abandoned talk_seconds ",
        ("risk", 3, 2, 1, 840),
        ("sale", 5, 3, 2, 840),
    )


def test_interaction_agent_load_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "interaction_agent_load_review"),
        "agent interactions resolved response_seconds channels ",
        ("AGT-0001", 2, 2, 3630, 2),
        ("AGT-0005", 2, 1, 2420, 2),
        ("AGT-0002", 1, 0, 90, 1),
        ("AGT-0003", 1, 1, 25, 1),
        ("AGT-0004", 1, 0, 1800, 1),
        ("AGT-0006", 1, 0, 120, 1),
    )


def test_callback_agent_backlog_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "callback_agent_backlog_review"),
        "agent callbacks due attempts earliest_due ",
        ("AGT-0001", 2, 1, 3, "2026-01-14T09:00:00+00:00"),
        ("AGT-0003", 1, 1, 1, "2026-01-16T10:00:00+00:00"),
        ("AGT-0005", 2, 1, 3, "2026-01-16T09:00:00+00:00"),
        ("AGT-0002", 2, 0, 5, "2026-01-15T12:00:00+00:00"),
        ("AGT-0004", 1, 0, 0, "2026-01-17T10:00:00+00:00"),
        ("AGT-0006", 1, 0, 0, "2026-01-16T11:00:00+00:00"),
    )


def test_ticket_agent_queue_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "ticket_agent_queue_review"),
        "agent queue tickets open_tickets urgent ",
        ("AGT-0001", "QUE-0001", 1, 1, 1),
        ("AGT-0002", "QUE-0001", 1, 1, 0),
        ("AGT-0003", "QUE-0003", 1, 1, 1),
        ("AGT-0004", "QUE-0003", 1, 1, 0),
        ("AGT-0005", "QUE-0004", 2, 1, 1),
        ("AGT-0006", "QUE-0004", 1, 1, 0),
        ("AGT-0001", "QUE-0002", 1, 0, 1),
    )


def test_escalation_agent_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "escalation_agent_review"),
        "agent escalations acknowledged highest_level first_raised ",
        ("AGT-0001", 2, 1, 2, "2026-01-12T10:00:00+00:00"),
        ("AGT-0002", 1, 0, 2, "2026-01-13T10:00:00+00:00"),
        ("AGT-0003", 1, 1, 2, "2026-01-15T14:30:00+00:00"),
        ("AGT-0005", 1, 1, 3, "2026-01-15T22:30:00+00:00"),
        ("AGT-0006", 1, 0, 1, "2026-01-15T23:00:00+00:00"),
    )


def test_survey_agent_score_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "survey_agent_score_review"),
        "agent responses score_total avg_score_x100 promoters detractors ",
        ("AGT-0003", 3, 14, 466, 3, 0),
        ("AGT-0005", 2, 9, 450, 2, 0),
        ("AGT-0001", 3, 11, 366, 2, 1),
        ("AGT-0002", 1, 3, 300, 0, 0),
        ("AGT-0004", 1, 2, 200, 0, 1),
        ("AGT-0006", 2, 4, 200, 0, 1),
    )


def test_call_handle_time_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "call_handle_time_review"),
        "queue completed_calls wait_seconds talk_seconds wrapup_seconds "
        "handle_seconds avg_handle_seconds ",
        ("QUE-0001", 2, 60, 420, 90, 570, 285),
        ("QUE-0003", 1, 15, 420, 45, 480, 480),
        ("QUE-0004", 2, 55, 840, 100, 995, 497),
    )


def test_call_outcome_mix_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "call_outcome_mix_review"),
        "queue status calls agents talk_seconds longest_wait ",
        ("QUE-0001", "completed", 2, 2, 420, 50),
        ("QUE-0002", "abandoned", 1, 1, 0, 90),
        ("QUE-0003", "abandoned", 1, 1, 0, 60),
        ("QUE-0003", "completed", 1, 1, 420, 15),
        ("QUE-0004", "abandoned", 1, 1, 0, 90),
        ("QUE-0004", "completed", 2, 2, 840, 35),
    )


def test_interaction_channel_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "interaction_channel_review"),
        "channel interactions resolved flagged_resolved response_seconds "
        "avg_response_seconds slowest_response ",
        ("chat", 4, 3, 2, 165, 41, 90),
        ("email", 3, 1, 1, 7800, 2600, 3600),
        ("sms", 1, 0, 0, 120, 120, 120),
    )


def test_callback_backlog_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "callback_backlog_review", as_of="2026-01-15"),
        "horizon callbacks attempts most_attempts earliest_due ",
        ("overdue", 1, 2, 2, "2026-01-14T09:00:00+00:00"),
        ("today", 1, 0, 0, "2026-01-15T12:00:00+00:00"),
        ("within_week", 5, 4, 2, "2026-01-16T09:00:00+00:00"),
    )


def test_ticket_priority_backlog_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "ticket_priority_backlog_review", as_of="2026-01-15"),
        "priority tickets overdue queues agents earliest_due ",
        ("urgent", 3, 1, 3, 3, "2026-01-12T09:00:00+00:00"),
        ("high", 1, 0, 1, 1, "2026-01-17T22:10:00+00:00"),
        ("normal", 2, 0, 2, 2, "2026-01-20T09:00:00+00:00"),
    )


def test_escalation_level_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "escalation_level_review"),
        "level status escalations tickets raisers first_raised ",
        (1, "raised", 2, 2, 2, "2026-01-14T10:00:00+00:00"),
        (2, "acknowledged", 2, 2, 2, "2026-01-12T10:00:00+00:00"),
        (2, "raised", 1, 1, 1, "2026-01-13T10:00:00+00:00"),
        (3, "acknowledged", 1, 1, 1, "2026-01-15T22:30:00+00:00"),
    )


def test_survey_score_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "survey_score_review"),
        "agent responses score_total avg_score_x100 promoters detractors lowest_score ",
        ("AGT-0003", 3, 14, 466, 3, 0, 4),
        ("AGT-0005", 2, 9, 450, 2, 0, 4),
        ("AGT-0001", 3, 11, 366, 2, 1, 2),
        ("AGT-0002", 1, 3, 300, 0, 0, 3),
        ("AGT-0004", 1, 2, 200, 0, 1, 2),
        ("AGT-0006", 2, 4, 200, 0, 1, 1),
    )


def test_agent_interaction_load_review_variant2_exact(store, seeder):
    seed_interactions_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_interaction_load_review"),
        "agent name completed_calls talk_seconds open_tickets pending_callbacks open_interactions ",
        ("AGT-0001", "Ann", 1, 300, 1, 2, 0),
        ("AGT-0002", "Bob", 1, 120, 1, 1, 1),
        ("AGT-0003", "Cara", 1, 420, 1, 1, 0),
        ("AGT-0004", "Dan", 0, 0, 1, 1, 1),
        ("AGT-0005", "Fay", 1, 540, 1, 1, 1),
        ("AGT-0006", "Gil", 1, 300, 1, 1, 1),
    )
