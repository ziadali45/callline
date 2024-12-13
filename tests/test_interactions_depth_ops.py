"""Exact-figure scenarios for interactions depth reports."""

import callline.reports_interactions_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, walk_record

REPORT_NAMES = [
    "disposition_call_load",
    "interaction_queue_channel_mix",
    "callback_agent_load",
    "ticket_customer_load",
    "escalation_raiser_load",
    "survey_call_load",
    "agent_ticket_depth",
    "queue_survey_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    maya = named_agent(seeder, "Maya")
    queue = seeder.seed("queue", name="Depth Q")
    call = seeder.seed(
        "call", queue=queue["id"], agent=maya["id"], talk_seconds=60, wait_seconds=10
    )
    walk_record(store, "call", call, "ringing", "answered", "completed")
    seeder.seed("interaction", queue=queue["id"], channel="chat", customer_ref="c1", resolved=True)
    seeder.seed("callback", queue=queue["id"], agent=maya["id"], attempts=1)
    ticket = seeder.seed(
        "ticket", queue=queue["id"], agent=maya["id"], priority="urgent", customer_ref="c1"
    )
    seeder.seed("escalation", ticket=ticket["id"], raised_by=maya["id"], level=2)
    seeder.seed("survey_response", agent=maya["id"], call=call["id"], score=5)
    for name in REPORT_NAMES:
        assert report_result(store, name)["rows"], name
    assert report_result(store, "ticket_customer_load")["rows"][0]["urgent"] == 1
    assert report_result(store, "queue_survey_depth")["rows"][0]["avg_score_x100"] == 500
