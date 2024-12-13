"""Exact-figure scenarios for interactions insight reports and actions."""

import callline.actions_interactions_insight
import callline.reports_interactions_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    named_agent,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

REPORT_NAMES = [
    "call_wait_bands_by_queue",
    "interaction_channel_resolution",
    "callback_attempt_load_by_queue",
    "ticket_priority_ageing_mix",
    "escalation_level_mix",
    "survey_score_bands_by_agent",
    "agent_contact_depth",
    "queue_contact_mix",
]
ACTION_NAMES = [
    "abandon_call_guard",
    "close_resolved_interaction_guard",
    "cancel_callback_guard",
    "review_survey_guard",
]


def scenario(store, seeder):
    maya = named_agent(seeder, "Maya")
    queue = seeder.seed("queue", name="Insight Q")
    calls = []
    for wait, status in [(10, "completed"), (30, "completed"), (90, "abandoned")]:
        call = seeder.seed(
            "call",
            queue=queue["id"],
            agent=maya["id"],
            wait_seconds=wait,
            talk_seconds=60 if status == "completed" else 0,
            wrapup_seconds=10,
        )
        if status == "completed":
            walk_record(store, "call", call, "ringing", "answered", "completed")
        else:
            walk_record(store, "call", call, "abandoned")
        calls.append(call)
    waiting = seeder.seed(
        "call",
        queue=queue["id"],
        agent=maya["id"],
        wait_seconds=45,
        talk_seconds=0,
        wrapup_seconds=0,
    )
    item = seeder.seed(
        "interaction",
        queue=queue["id"],
        agent=maya["id"],
        channel="chat",
        customer_ref="cust-1",
        first_response_seconds=30,
        resolved=True,
    )
    walk_record(store, "interaction", item, "pending", "resolved")
    seeder.seed(
        "interaction",
        queue=queue["id"],
        channel="email",
        customer_ref="cust-2",
        first_response_seconds=90,
        resolved=False,
    )
    callback = seeder.seed(
        "callback",
        queue=queue["id"],
        agent=maya["id"],
        attempts=4,
        phone_number="+441111",
        reason="follow up",
    )
    ticket = seeder.seed(
        "ticket",
        queue=queue["id"],
        agent=maya["id"],
        priority="high",
        subject="help",
        customer_ref="cust-1",
    )
    seeder.seed(
        "escalation",
        ticket=ticket["id"],
        raised_by=maya["id"],
        level=2,
        reason="sla",
        raised_at="2026-01-16T09:00:00+00:00",
    )
    survey = seeder.seed("survey_response", agent=maya["id"], score=2, call=calls[0]["id"])
    seeder.seed("survey_response", agent=maya["id"], score=5)
    return queue, maya, waiting, item, callback, survey


def test_registered_and_empty(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "interactions")
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    scenario(store, seeder)
    assert row_tuples(
        report_result(store, "call_wait_bands_by_queue"),
        "queue calls under_20 wait_20_60 over_60 avg_wait_x100 max_wait abandoned completed",
    ) == [("Insight Q", 4, 1, 2, 1, 4375, 90, 1, 2)]
    assert row_tuples(
        report_result(store, "interaction_channel_resolution"),
        "channel interactions resolved open_items pending closed resolved_bp "
        "avg_first_response_x100 queues",
    ) == [("chat", 1, 1, 0, 0, 0, 10000, 3000, 1), ("email", 1, 0, 1, 0, 0, 0, 9000, 1)]
    assert row_tuples(
        report_result(store, "callback_attempt_load_by_queue"),
        "queue callbacks attempts avg_attempts_x100 max_attempts due completed failed high_attempt",
    ) == [("Insight Q", 1, 4, 400, 4, 0, 0, 0, 1)]
    assert row_tuples(
        report_result(store, "ticket_priority_ageing_mix"),
        "priority tickets open_tickets resolved closed unassigned queues customers finished_bp",
    ) == [("high", 1, 1, 0, 0, 0, 1, 1, 0)]
    assert row_tuples(
        report_result(store, "escalation_level_mix"),
        "level escalations raised acknowledged resolved tickets raisers resolved_bp",
    ) == [(2, 1, 1, 0, 0, 1, 1, 0)]
    assert row_tuples(
        report_result(store, "survey_score_bands_by_agent"),
        "agent responses promoters passives detractors avg_score_x100 actioned with_call",
    ) == [("Maya", 2, 1, 0, 1, 350, 0, 1)]
    assert row_tuples(
        report_result(store, "agent_contact_depth"),
        "agent calls interactions tickets callbacks surveys",
    ) == [("Maya", 4, 1, 1, 1, 2)]
    assert row_tuples(
        report_result(store, "queue_contact_mix"),
        "queue calls interactions tickets callbacks abandoned_calls",
    ) == [("Insight Q", 4, 2, 1, 1, 1)]


def test_actions_exact_and_refusals(store, seeder):
    _queue, _maya, waiting, item, callback, survey = scenario(store, seeder)
    refusals(
        store,
        "abandon_call_guard",
        ("abandon_reason_short", {"call": waiting["code"], "reason": "short"}),
    )
    result = act(store, "abandon_call_guard", call=waiting["code"], reason="caller hung up")
    assert result["status"] == "abandoned" and result["wait_seconds"] == 45
    result = act(
        store,
        "close_resolved_interaction_guard",
        interaction=item["code"],
        reason="customer confirmed",
    )
    assert result["status"] == "closed"
    result = act(
        store, "cancel_callback_guard", callback=callback["code"], reason="customer cancelled"
    )
    assert result["status"] == "cancelled" and result["attempts"] == 4
    result = act(store, "review_survey_guard", survey=survey["code"], reason="detractor review")
    assert result["status"] == "reviewed" and result["detractor"] is True
    assert status_of(store, "survey_response", survey["code"]) == "reviewed"
