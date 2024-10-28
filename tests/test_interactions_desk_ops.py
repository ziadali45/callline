"""Exact-figure scenarios for the interactions-desk reports and actions.

One shared scenario seeds queues, agents, dispositions, calls,
interactions, callbacks, tickets, escalations, and surveys. Report
assertions are whole ordered rows (every column named in the key
string) plus alert counts, hand-computed at ``AS_OF``; ratios are
integer basis points. Action payloads are exact dicts and refusal
tables assert the stable code with records unchanged.
"""

import callline.actions_interactions_desk
import callline.reports_interactions_contact
import callline.reports_interactions_desk  # noqa: F401  (registers the desk)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    move_record,
    named_agent,
    refuse_action,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15T12:00:00+00:00"
REPORT_NAMES = [
    "channel_mix_by_queue",
    "channel_mix_overall",
    "voice_vs_digital_mix_by_queue",
    "handle_time_bands",
    "handle_time_distribution_by_queue",
    "handle_time_by_agent_spread",
    "call_outcome_mix_by_queue",
    "callback_promise_outcomes_by_queue",
    "callback_promise_by_reason",
    "callback_attempt_outcomes",
    "callback_agent_promise_load",
    "survey_response_rate_by_queue",
    "survey_response_rate_by_agent",
    "survey_score_by_queue",
    "survey_comment_coverage_by_score",
    "escalation_reasons",
    "escalation_reason_by_level",
    "escalation_repeat_tickets",
    "interaction_backlog_by_channel",
]
ACTION_NAMES = [
    "reschedule_callback_promise",
    "acknowledge_escalation_guard",
    "resolve_escalation_guard",
    "close_interaction_guard",
    "complete_call_disposition_guard",
]
PATHS = {
    ("call", "ringing"): ("ringing",),
    ("call", "answered"): ("ringing", "answered"),
    ("call", "completed"): ("ringing", "answered", "completed"),
    ("call", "abandoned"): ("abandoned",),
    ("interaction", "pending"): ("pending",),
    ("interaction", "resolved"): ("pending", "resolved"),
    ("interaction", "closed"): ("pending", "resolved", "closed"),
    ("callback", "due"): ("due",),
    ("callback", "completed"): ("due", "completed"),
    ("callback", "failed"): ("due", "failed"),
    ("callback", "cancelled"): ("cancelled",),
    ("ticket", "assigned"): ("assigned",),
    ("ticket", "in_progress"): ("assigned", "in_progress"),
    ("ticket", "resolved"): ("assigned", "in_progress", "waiting", "resolved"),
    ("escalation", "acknowledged"): ("acknowledged",),
    ("escalation", "resolved"): ("acknowledged", "resolved"),
    ("survey_response", "reviewed"): ("reviewed",),
    ("survey_response", "actioned"): ("reviewed", "actioned"),
}
# queue, agent, status, wait, talk, wrapup, disposition
CALLS = [
    ("Support", "Maya", "completed", 20, 180, 60, "Resolved"),
    ("Support", "Maya", "completed", 45, 600, 120, "Sale"),
    ("Support", "Omar", "completed", 10, 90, 30, "Callback owed"),
    ("Support", "Omar", "completed", 90, 1500, 300, "Resolved"),
    ("Digital", "Maya", "completed", 15, 240, 60, "Resolved"),
    ("Digital", "Omar", "completed", 5, 60, 60, "Callback owed"),
    ("Support", None, "abandoned", 120, 0, 0, None),
    ("Digital", None, "abandoned", 60, 0, 0, None),
    ("Support", "Maya", "answered", 30, 100, 0, None),
    ("Digital", None, "ringing", 25, 0, 0, None),
    ("Support", None, "queued", 0, 0, 0, None),
    ("Support", "Omar", "completed", 12, 120, 0, "Resolved"),
]
# queue, agent, channel, customer, started_at, first_response, resolved, status
INTERACTIONS = [
    ("Digital", "Maya", "chat", "cust-a", "2026-02-14T09:00:00+00:00", 30, True, "closed"),
    ("Digital", "Omar", "chat", "cust-b", "2026-02-14T12:00:00+00:00", 90, False, "pending"),
    ("Digital", "Maya", "email", "cust-c", "2026-02-13T09:00:00+00:00", 600, True, "resolved"),
    ("Digital", None, "email", "cust-d", "2026-02-15T06:00:00+00:00", None, False, "open"),
    ("Support", "Omar", "sms", "cust-e", "2026-02-14T09:00:00+00:00", 45, True, "closed"),
    ("Support", "Maya", "social", "cust-f", "2026-02-13T12:00:00+00:00", 400, False, "pending"),
    ("Digital", "Omar", "sms", "cust-g", "2026-02-14T10:00:00+00:00", 20, True, "resolved"),
    ("Digital", "Maya", "chat", "cust-a", "2026-02-15T11:00:00+00:00", 150, False, "open"),
]
# queue, agent, reason, due_at, attempts, status
CALLBACKS = [
    ("Support", "Maya", "billing", "2026-02-14T12:00:00+00:00", 1, "completed"),
    ("Support", "Maya", "billing", "2026-02-13T12:00:00+00:00", 2, "failed"),
    ("Support", "Omar", "billing", "2026-02-15T06:00:00+00:00", 1, "due"),
    ("Support", "Omar", "technical", "2026-02-16T12:00:00+00:00", 0, "scheduled"),
    ("Digital", "Maya", "technical", "2026-02-10T12:00:00+00:00", 3, "completed"),
    ("Digital", None, "technical", "2026-02-12T12:00:00+00:00", 4, "due"),
    ("Digital", "Omar", "billing", "2026-02-20T12:00:00+00:00", 0, "scheduled"),
    ("Support", "Maya", "technical", "2026-02-01T12:00:00+00:00", 5, "failed"),
    ("Digital", "Omar", "retention", "2026-02-14T12:00:00+00:00", 0, "cancelled"),
]
# queue, agent, priority, customer, status
TICKETS = [
    ("Support", "Maya", "urgent", "cust-a", "in_progress"),
    ("Support", "Omar", "high", "cust-b", "assigned"),
    ("Digital", "Maya", "normal", "cust-c", "resolved"),
    ("Digital", "Omar", "low", "cust-d", "open"),
]
# ticket index, raiser, level, reason, raised_at, status
ESCALATIONS = [
    (0, "Maya", 2, "sla_risk", "2026-02-14T12:00:00+00:00", "acknowledged"),
    (0, "Omar", 3, "sla_risk", "2026-02-15T06:00:00+00:00", "raised"),
    (1, "Omar", 1, "billing_dispute", "2026-02-10T12:00:00+00:00", "resolved"),
    (2, "Maya", 2, "billing_dispute", "2026-02-12T12:00:00+00:00", "resolved"),
    (3, "Omar", 1, "technical_blocker", "2026-02-13T12:00:00+00:00", "raised"),
    (1, "Maya", 2, "sla_risk", "2026-02-11T12:00:00+00:00", "acknowledged"),
]
# call index or None, agent, score, comment or None, status
SURVEYS = [
    (0, "Maya", 5, "great", "actioned"),
    (1, "Maya", 2, "slow", "received"),
    (2, "Omar", 4, None, "reviewed"),
    (4, "Maya", 5, "great", "actioned"),
    (None, "Omar", 1, "rude", "received"),
    (5, "Omar", 3, "okay", "reviewed"),
]


def put(store, seeder, entity, target, **values):
    record = seeder.seed(entity, **values)
    steps = PATHS.get((entity, target), ())
    return walk_record(store, entity, record, *steps) if steps else record


def scenario(store, seeder):
    queues = {
        n: seeder.seed("queue", name=n, channel=c)
        for n, c in [("Support", "voice"), ("Digital", "chat")]
    }
    agents = {}
    for name in ("Maya", "Omar"):
        agents[name] = walk_record(store, "agent", named_agent(seeder, name), "training", "active")
    dispositions = {}
    for name, owed, sale in [
        ("Resolved", False, False),
        ("Callback owed", True, False),
        ("Sale", False, True),
    ]:
        dispositions[name] = seeder.seed(
            "disposition",
            name=name,
            category="outcome",
            requires_callback=owed,
            counts_as_sale=sale,
        )
    calls = []
    for i, (queue, agent, status, wait, talk, wrap, disp) in enumerate(CALLS):
        values = {
            "queue": queues[queue]["id"],
            "caller_number": f"+100{i}",
            "started_at": "2026-02-15T09:00:00+00:00",
            "wait_seconds": wait,
            "talk_seconds": talk,
            "wrapup_seconds": wrap,
        }
        if agent:
            values["agent"] = agents[agent]["id"]
        if disp:
            values["disposition"] = dispositions[disp]["id"]
        calls.append(put(store, seeder, "call", status, **values))
    for queue, agent, channel, customer, started, first, resolved, status in INTERACTIONS:
        values = {
            "queue": queues[queue]["id"],
            "channel": channel,
            "customer_ref": customer,
            "started_at": started,
            "resolved": resolved,
        }
        if agent:
            values["agent"] = agents[agent]["id"]
        if first is not None:
            values["first_response_seconds"] = first
        put(store, seeder, "interaction", status, **values)
    for i, (queue, agent, reason, due, attempts, status) in enumerate(CALLBACKS):
        values = {
            "queue": queues[queue]["id"],
            "phone_number": f"+200{i}",
            "due_at": due,
            "attempts": attempts,
            "reason": reason,
        }
        if agent:
            values["agent"] = agents[agent]["id"]
        put(store, seeder, "callback", status, **values)
    tickets = []
    for i, (queue, agent, priority, customer, status) in enumerate(TICKETS):
        tickets.append(
            put(
                store,
                seeder,
                "ticket",
                status,
                queue=queues[queue]["id"],
                agent=agents[agent]["id"],
                subject=f"Ticket {i}",
                priority=priority,
                opened_at="2026-02-10T09:00:00+00:00",
                due_at="2026-02-20T09:00:00+00:00",
                customer_ref=customer,
            )
        )
    for ticket, raiser, level, reason, raised, status in ESCALATIONS:
        put(
            store,
            seeder,
            "escalation",
            status,
            ticket=tickets[ticket]["id"],
            raised_by=agents[raiser]["id"],
            level=level,
            reason=reason,
            raised_at=raised,
        )
    for call, agent, score, comment, status in SURVEYS:
        values = {
            "agent": agents[agent]["id"],
            "score": score,
            "received_at": "2026-02-15T10:00:00+00:00",
        }
        if call is not None:
            values["call"] = calls[call]["id"]
        if comment:
            values["comment"] = comment
        put(store, seeder, "survey_response", status, **values)
    return {"ticket_codes": [t["code"] for t in tickets]}


def test_interactions_desk_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "interactions")
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    banded = {
        "handle_time_bands": (
            "band calls share_bp talk_seconds wrapup_seconds avg_handle_x100",
            [
                ("0-119", 0, 0, 0, 0, 0),
                ("120-299", 0, 0, 0, 0, 0),
                ("300-599", 0, 0, 0, 0, 0),
                ("600-1199", 0, 0, 0, 0, 0),
                ("1200+", 0, 0, 0, 0, 0),
            ],
        )
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


def test_channel_mix_reports_exact(store, seeder):
    scenario(store, seeder)
    by_queue = report_result(store, "channel_mix_by_queue")
    assert by_queue["alerts"] == 1
    keys = "queue channel interactions share_bp resolved_flag still_open unanswered"
    assert row_tuples(by_queue, keys + " avg_first_response_x100") == [
        ("Digital", "chat", 3, 5000, 1, 2, 0, 9000),
        ("Digital", "email", 2, 3333, 1, 1, 1, 60000),
        ("Digital", "sms", 1, 1666, 1, 0, 0, 2000),
        ("Support", "sms", 1, 5000, 1, 0, 0, 4500),
        ("Support", "social", 1, 5000, 0, 1, 0, 40000),
    ]
    overall = report_result(store, "channel_mix_overall")
    assert overall["alerts"] == 1
    keys = "channel interactions share_bp customers resolved_flag finished still_open"
    assert row_tuples(overall, keys + " finished_bp unanswered avg_first_response_x100") == [
        ("chat", 3, 3750, 2, 1, 1, 2, 3333, 0, 9000),
        ("email", 2, 2500, 2, 1, 1, 1, 5000, 1, 60000),
        ("sms", 2, 2500, 2, 2, 2, 0, 10000, 0, 3250),
        ("social", 1, 1250, 1, 0, 0, 1, 0, 0, 40000),
    ]
    mix = report_result(store, "voice_vs_digital_mix_by_queue")
    assert mix["alerts"] == 2
    keys = "queue voice_calls digital total_contacts voice_bp digital_bp abandoned abandon_bp"
    assert row_tuples(mix, keys) == [
        ("Digital", 4, 6, 10, 4000, 6000, 1, 2500),
        ("Support", 8, 2, 10, 8000, 2000, 1, 1250),
    ]


def test_handle_time_and_outcome_reports_exact(store, seeder):
    scenario(store, seeder)
    bands = report_result(store, "handle_time_bands")
    assert bands["alerts"] == 1
    keys = "band calls share_bp talk_seconds wrapup_seconds avg_handle_x100"
    assert row_tuples(bands, keys) == [
        ("0-119", 0, 0, 0, 0, 0),
        ("120-299", 4, 5714, 450, 150, 15000),
        ("300-599", 1, 1428, 240, 60, 30000),
        ("600-1199", 1, 1428, 600, 120, 72000),
        ("1200+", 1, 1428, 1500, 300, 180000),
    ]
    queues = report_result(store, "handle_time_distribution_by_queue")
    assert queues["alerts"] == 1
    keys = "queue calls min_handle max_handle avg_handle_x100 short_calls long_calls long_bp"
    assert row_tuples(queues, keys + " talk_seconds wrapup_seconds wrapup_share_bp") == [
        ("Support", 5, 120, 1800, 60000, 2, 2, 4000, 2490, 510, 1700),
        ("Digital", 2, 120, 300, 21000, 1, 0, 0, 300, 120, 2857),
    ]
    agents = report_result(store, "handle_time_by_agent_spread")
    assert agents["alerts"] == 1
    keys = "agent calls min_handle max_handle spread_seconds avg_handle_x100 long_calls"
    assert row_tuples(agents, keys + " long_bp wrapup_share_bp") == [
        ("Omar", 4, 120, 1800, 1680, 54000, 1, 2500, 1805),
        ("Maya", 3, 240, 720, 480, 42000, 1, 3333, 1904),
    ]
    outcomes = report_result(store, "call_outcome_mix_by_queue")
    assert outcomes["alerts"] == 2
    keys = "queue offered completed abandoned in_flight completed_bp abandon_bp"
    assert row_tuples(outcomes, keys + " unassigned dispositioned") == [
        ("Digital", 4, 2, 1, 1, 5000, 2500, 2, 2),
        ("Support", 8, 5, 1, 2, 6250, 1250, 2, 5),
    ]


def test_callback_promise_reports_exact(store, seeder):
    scenario(store, seeder)
    queues = report_result(store, "callback_promise_outcomes_by_queue", as_of=AS_OF)
    assert queues["alerts"] == 2
    keys = "queue promises completed failed cancelled open_overdue open_not_due"
    assert row_tuples(queues, keys + " completion_bp kept_bp attempts_total avg_attempts_x100") == [
        ("Support", 5, 1, 2, 0, 1, 1, 3333, 2500, 9, 180),
        ("Digital", 4, 1, 0, 1, 1, 1, 10000, 5000, 7, 175),
    ]
    reasons = report_result(store, "callback_promise_by_reason", as_of=AS_OF)
    assert reasons["alerts"] == 2
    keys = "reason promises completed failed cancelled open_overdue first_attempt_completed"
    assert row_tuples(reasons, keys + " kept_bp avg_attempts_x100") == [
        ("retention", 1, 0, 0, 1, 0, 0, 0, 0),
        ("billing", 4, 1, 1, 0, 1, 1, 3333, 100),
        ("technical", 4, 1, 1, 0, 1, 0, 3333, 300),
    ]
    attempts = report_result(store, "callback_attempt_outcomes", as_of=AS_OF)
    assert attempts["alerts"] == 2
    keys = "attempts callbacks completed failed still_open cancelled completion_bp open_overdue"
    assert row_tuples(attempts, keys) == [
        (0, 3, 0, 0, 2, 1, 0, 0),
        (1, 2, 1, 0, 1, 0, 10000, 1),
        (2, 1, 0, 1, 0, 0, 0, 0),
        (3, 1, 1, 0, 0, 0, 10000, 0),
        (4, 1, 0, 0, 1, 0, 0, 1),
        (5, 1, 0, 1, 0, 0, 0, 0),
    ]
    agents = report_result(store, "callback_agent_promise_load", as_of=AS_OF)
    assert agents["alerts"] == 2
    keys = "agent promises completed failed cancelled open_overdue open_not_due kept_bp"
    assert row_tuples(agents, keys + " attempts_total") == [
        ("Omar", 4, 0, 0, 1, 1, 2, 0, 1),
        ("unassigned", 1, 0, 0, 0, 1, 0, 0, 4),
        ("Maya", 4, 2, 2, 0, 0, 0, 5000, 11),
    ]


def test_survey_response_reports_exact(store, seeder):
    scenario(store, seeder)
    queues = report_result(store, "survey_response_rate_by_queue")
    assert queues["alerts"] == 1
    keys = "queue completed_calls responses response_bp without_response avg_score_x100"
    assert row_tuples(queues, keys + " promoters detractors") == [
        ("Support", 5, 3, 6000, 2, 366, 1, 1),
        ("Digital", 2, 2, 10000, 0, 400, 1, 0),
    ]
    agents = report_result(store, "survey_response_rate_by_agent")
    assert agents["alerts"] == 2
    keys = "agent completed_calls linked_responses unlinked_responses response_bp"
    assert row_tuples(agents, keys + " avg_score_x100 promoters detractors") == [
        ("Omar", 4, 2, 1, 5000, 266, 0, 1),
        ("Maya", 3, 3, 0, 10000, 400, 2, 1),
    ]
    scores = report_result(store, "survey_score_by_queue")
    assert scores["alerts"] == 1
    keys = "queue responses avg_score_x100 promoters mid_scores detractors net_bp"
    assert row_tuples(scores, keys + " unreviewed reviewed actioned") == [
        ("Support", 3, 366, 1, 1, 1, 0, 1, 1, 1),
        ("Digital", 2, 400, 1, 1, 0, 5000, 0, 1, 1),
    ]
    comments = report_result(store, "survey_comment_coverage_by_score")
    assert comments["alerts"] == 2
    keys = "score responses with_comment comment_bp unreviewed reviewed actioned unreviewed_low"
    assert row_tuples(comments, keys) == [
        (5, 2, 2, 10000, 0, 0, 2, 0),
        (4, 1, 0, 0, 0, 1, 0, 0),
        (3, 1, 1, 10000, 0, 1, 0, 0),
        (2, 1, 1, 10000, 1, 0, 0, 1),
        (1, 1, 1, 10000, 1, 0, 0, 1),
    ]


def test_escalation_and_backlog_reports_exact(store, seeder):
    codes = scenario(store, seeder)["ticket_codes"]
    reasons = report_result(store, "escalation_reasons", as_of=AS_OF)
    assert reasons["alerts"] == 1
    keys = "reason escalations share_bp raised acknowledged still_open resolved level_3"
    assert row_tuples(reasons, keys + " level_3_open avg_level_x100 oldest_open_hours") == [
        ("sla_risk", 3, 5000, 1, 2, 3, 0, 1, 1, 233, 96),
        ("billing_dispute", 2, 3333, 0, 0, 0, 2, 0, 0, 150, 0),
        ("technical_blocker", 1, 1666, 1, 0, 1, 0, 0, 0, 100, 48),
    ]
    levels = report_result(store, "escalation_reason_by_level")
    assert levels["alerts"] == 1
    keys = "reason level escalations share_within_reason_bp still_open resolved resolved_bp"
    assert row_tuples(levels, keys + " tickets") == [
        ("billing_dispute", 1, 1, 5000, 0, 1, 10000, 1),
        ("billing_dispute", 2, 1, 5000, 0, 1, 10000, 1),
        ("sla_risk", 2, 2, 6666, 2, 0, 0, 2),
        ("sla_risk", 3, 1, 3333, 1, 0, 0, 1),
        ("technical_blocker", 1, 1, 10000, 1, 0, 0, 1),
    ]
    repeats = report_result(store, "escalation_repeat_tickets", as_of=AS_OF)
    assert repeats["alerts"] == 1
    keys = "ticket queue priority status escalations max_level open_escalations"
    keys += " distinct_reasons first_raised_at last_raised_at oldest_open_hours"
    assert row_tuples(repeats, keys) == [
        (
            codes[0],
            "Support",
            "urgent",
            "in_progress",
            2,
            3,
            2,
            1,
            "2026-02-14T12:00:00+00:00",
            "2026-02-15T06:00:00+00:00",
            24,
        ),
        (
            codes[1],
            "Support",
            "high",
            "assigned",
            2,
            2,
            1,
            2,
            "2026-02-10T12:00:00+00:00",
            "2026-02-11T12:00:00+00:00",
            96,
        ),
    ]
    backlog = report_result(store, "interaction_backlog_by_channel", as_of=AS_OF)
    assert backlog["alerts"] == 2
    keys = "channel backlog untouched pending unanswered stale_24h oldest_age_hours"
    assert row_tuples(backlog, keys + " avg_age_hours_x10 resolved_flag_open") == [
        ("social", 1, 0, 1, 0, 1, 48, 480, 0),
        ("chat", 2, 1, 1, 0, 1, 24, 125, 0),
        ("email", 1, 1, 0, 1, 0, 6, 60, 0),
    ]


def desk_agent(store, seeder, name, *, active=True):
    agent = named_agent(seeder, name)
    return walk_record(store, "agent", agent, "training", "active") if active else agent


def desk_ticket(store, seeder, queue, agent, status="open", customer="cust-x"):
    return put(
        store,
        seeder,
        "ticket",
        status,
        queue=queue["id"],
        agent=agent["id"],
        subject="Desk ticket",
        priority="high",
        opened_at="2026-02-10T09:00:00+00:00",
        due_at="2026-02-20T09:00:00+00:00",
        customer_ref=customer,
    )


def test_reschedule_callback_promise_exact_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    base = {
        "queue": queue["id"],
        "phone_number": "+300",
        "due_at": "2026-02-16T12:00:00+00:00",
        "attempts": 1,
        "reason": "billing",
    }
    callback = seeder.seed("callback", **base)
    duplicate = seeder.seed("callback", **{**base, "due_at": "2026-02-17T12:00:00+00:00"})
    due = put(store, seeder, "callback", "due", **{**base, "phone_number": "+301"})
    spent = seeder.seed("callback", **{**base, "phone_number": "+302", "attempts": 5})
    good = {
        "new_due_at": "2026-02-18T12:00:00+00:00",
        "as_of": AS_OF,
        "reason": "customer asked later",
    }
    refusals = [
        ("callback_reason_short", {"callback": callback["code"], **good, "reason": "short"}),
        ("callback_not_scheduled", {"callback": due["code"], **good}),
        ("callback_attempts_exhausted", {"callback": spent["code"], **good}),
        ("callback_due_not_future", {"callback": callback["code"], **good, "new_due_at": AS_OF}),
        (
            "callback_due_not_extended",
            {"callback": callback["code"], **good, "new_due_at": "2026-02-16T06:00:00+00:00"},
        ),
        ("callback_duplicate_open", {"callback": callback["code"], **good}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "reschedule_callback_promise", **params)
    assert status_of(store, "callback", callback["code"]) == "scheduled"
    move_record(store, "callback", duplicate, "cancelled")
    assert act(store, "reschedule_callback_promise", callback=callback["code"], **good) == {
        "callback": callback["code"],
        "status": "scheduled",
        "attempts": 1,
        "old_due_at": "2026-02-16T12:00:00+00:00",
        "new_due_at": "2026-02-18T12:00:00+00:00",
        "pushed_hours": 48,
    }


def test_acknowledge_escalation_guard_exact_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    maya, omar = desk_agent(store, seeder, "Maya"), desk_agent(store, seeder, "Omar")
    priya = desk_agent(store, seeder, "Priya", active=False)
    ticket = desk_ticket(store, seeder, queue, maya)
    finished = desk_ticket(store, seeder, queue, maya, "resolved", "cust-y")
    esc = {
        "ticket": ticket["id"],
        "raised_by": maya["id"],
        "level": 2,
        "reason": "sla_risk",
        "raised_at": "2026-02-15T06:00:00+00:00",
    }
    escalation = seeder.seed("escalation", **esc)
    acked = put(store, seeder, "escalation", "acknowledged", **esc)
    orphan = seeder.seed("escalation", **{**esc, "ticket": finished["id"]})
    good = {"agent": omar["code"], "reason": "taking ownership now"}
    refusals = [
        ("escalation_reason_short", {"escalation": escalation["code"], **good, "reason": "short"}),
        ("escalation_not_raised", {"escalation": acked["code"], **good}),
        ("agent_not_active", {"escalation": escalation["code"], **good, "agent": priya["code"]}),
        (
            "escalation_self_acknowledge",
            {"escalation": escalation["code"], **good, "agent": maya["code"]},
        ),
        ("escalation_ticket_finished", {"escalation": orphan["code"], **good}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "acknowledge_escalation_guard", **params)
    assert status_of(store, "escalation", escalation["code"]) == "raised"
    assert act(store, "acknowledge_escalation_guard", escalation=escalation["code"], **good) == {
        "escalation": escalation["code"],
        "status": "acknowledged",
        "level": 2,
        "ticket": ticket["code"],
        "acknowledged_by": omar["code"],
    }


def test_resolve_escalation_guard_exact_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    maya = desk_agent(store, seeder, "Maya")
    finished = desk_ticket(store, seeder, queue, maya, "resolved")
    open_ticket = desk_ticket(store, seeder, queue, maya, "open", "cust-y")
    esc = {
        "ticket": finished["id"],
        "raised_by": maya["id"],
        "reason": "sla_risk",
        "raised_at": "2026-02-14T12:00:00+00:00",
    }
    escalation = put(store, seeder, "escalation", "acknowledged", level=2, **esc)
    put(store, seeder, "escalation", "acknowledged", level=1, **esc)
    raised = seeder.seed("escalation", level=1, **esc)
    blocked = put(
        store, seeder, "escalation", "acknowledged", level=1, **{**esc, "ticket": open_ticket["id"]}
    )
    higher = seeder.seed("escalation", level=3, **{**esc, "ticket": open_ticket["id"]})
    good = {"reason": "ticket finished and verified"}
    refusals = [
        ("escalation_reason_short", {"escalation": escalation["code"], "reason": "short"}),
        ("escalation_not_acknowledged", {"escalation": raised["code"], **good}),
        ("escalation_higher_open", {"escalation": blocked["code"], **good}),
    ]
    # The ticket-open case needs the higher escalation gone first.
    for code, params in refusals:
        refuse_action(store, code, "resolve_escalation_guard", **params)
    walk_record(store, "escalation", higher, "acknowledged", "resolved")
    refuse_action(
        store,
        "escalation_ticket_open",
        "resolve_escalation_guard",
        escalation=blocked["code"],
        **good,
    )
    assert status_of(store, "escalation", escalation["code"]) == "acknowledged"
    assert act(store, "resolve_escalation_guard", escalation=escalation["code"], **good) == {
        "escalation": escalation["code"],
        "status": "resolved",
        "level": 2,
        "ticket": finished["code"],
        "remaining_open": 2,
    }


def test_close_interaction_guard_exact_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Digital", channel="chat")
    maya = desk_agent(store, seeder, "Maya")
    ticket = desk_ticket(store, seeder, queue, maya, "open", "cust-a")
    base = {
        "queue": queue["id"],
        "agent": maya["id"],
        "channel": "chat",
        "started_at": "2026-02-15T09:00:00+00:00",
        "first_response_seconds": 30,
        "resolved": True,
    }
    interaction = put(store, seeder, "interaction", "pending", customer_ref="cust-a", **base)
    closed = put(store, seeder, "interaction", "closed", customer_ref="cust-z", **base)
    unresolved = put(
        store,
        seeder,
        "interaction",
        "pending",
        customer_ref="cust-b",
        **{**base, "resolved": False},
    )
    unanswered = seeder.seed(
        "interaction",
        queue=queue["id"],
        channel="email",
        customer_ref="cust-c",
        started_at=base["started_at"],
        resolved=True,
    )
    good = {"reason": "customer confirmed resolved"}
    refusals = [
        ("interaction_reason_short", {"interaction": interaction["code"], "reason": "short"}),
        ("interaction_already_finished", {"interaction": closed["code"], **good}),
        ("interaction_not_resolved", {"interaction": unresolved["code"], **good}),
        ("interaction_unanswered", {"interaction": unanswered["code"], **good}),
        ("interaction_open_ticket", {"interaction": interaction["code"], **good}),
    ]
    for code, params in refusals:
        refuse_action(store, code, "close_interaction_guard", **params)
    assert status_of(store, "interaction", interaction["code"]) == "pending"
    walk_record(store, "ticket", ticket, "assigned", "in_progress", "waiting", "resolved")
    assert act(store, "close_interaction_guard", interaction=interaction["code"], **good) == {
        "interaction": interaction["code"],
        "status": "closed",
        "channel": "chat",
        "customer_ref": "cust-a",
    }


def test_complete_call_disposition_guard_exact_and_refusals(store, seeder):
    queue = seeder.seed("queue", name="Support", channel="voice")
    maya = desk_agent(store, seeder, "Maya")
    dispositions = {}
    for name, owed, sale in [
        ("Resolved", False, False),
        ("Callback owed", True, False),
        ("Sale", False, True),
        ("Old code", False, False),
    ]:
        dispositions[name] = seeder.seed(
            "disposition",
            name=name,
            category="outcome",
            requires_callback=owed,
            counts_as_sale=sale,
        )
    move_record(store, "disposition", dispositions["Old code"], "retired")
    base = {
        "queue": queue["id"],
        "agent": maya["id"],
        "caller_number": "+400",
        "started_at": "2026-02-15T09:00:00+00:00",
        "wait_seconds": 20,
        "talk_seconds": 180,
        "wrapup_seconds": 60,
    }
    call = put(store, seeder, "call", "answered", **base)
    queued = seeder.seed("call", **{**base, "caller_number": "+401"})
    silent = put(
        store, seeder, "call", "answered", **{**base, "caller_number": "+402", "talk_seconds": 0}
    )
    agentless = put(
        store,
        seeder,
        "call",
        "answered",
        queue=queue["id"],
        caller_number="+403",
        started_at=base["started_at"],
        wait_seconds=5,
        talk_seconds=90,
        wrapup_seconds=10,
    )
    blocker = seeder.seed(
        "callback",
        queue=queue["id"],
        phone_number="+400",
        due_at="2026-02-16T09:00:00+00:00",
        attempts=0,
        reason="billing",
    )
    owed = dispositions["Callback owed"]["code"]
    good = {"disposition": dispositions["Resolved"]["code"], "reason": "wrapped up cleanly"}
    refusals = [
        ("disposition_reason_short", {"call": call["code"], **good, "reason": "short"}),
        ("call_not_answered", {"call": queued["code"], **good}),
        (
            "disposition_retired",
            {"call": call["code"], **good, "disposition": dispositions["Old code"]["code"]},
        ),
        ("call_no_talk", {"call": silent["code"], **good}),
        ("callback_due_missing", {"call": call["code"], **good, "disposition": owed}),
        (
            "callback_due_before_call",
            {
                "call": call["code"],
                **good,
                "disposition": owed,
                "callback_due": "2026-02-15T08:00:00+00:00",
            },
        ),
        (
            "callback_already_open",
            {
                "call": call["code"],
                **good,
                "disposition": owed,
                "callback_due": "2026-02-16T09:00:00+00:00",
            },
        ),
        (
            "sale_agent_missing",
            {"call": agentless["code"], **good, "disposition": dispositions["Sale"]["code"]},
        ),
    ]
    for code, params in refusals:
        refuse_action(store, code, "complete_call_disposition_guard", **params)
    assert status_of(store, "call", call["code"]) == "answered"
    move_record(store, "callback", blocker, "cancelled")
    result = act(
        store,
        "complete_call_disposition_guard",
        call=call["code"],
        disposition=owed,
        callback_due="2026-02-16T09:00:00+00:00",
        reason="callback promised",
    )
    callback_code = result.pop("callback")
    assert result == {
        "call": call["code"],
        "status": "completed",
        "disposition": owed,
        "handle_seconds": 240,
    }
    assert status_of(store, "callback", callback_code) == "scheduled"
    plain = put(store, seeder, "call", "answered", **{**base, "caller_number": "+404"})
    assert act(store, "complete_call_disposition_guard", call=plain["code"], **good) == {
        "call": plain["code"],
        "status": "completed",
        "disposition": dispositions["Resolved"]["code"],
        "handle_seconds": 240,
        "callback": "",
    }
