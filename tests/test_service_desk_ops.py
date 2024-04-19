"""Seeded exact-figure scenarios for service desk depth.

Every report assertion is the whole ordered row list, hand-computed
from the seed; ratios are integer basis points. ``AS_OF`` is the bound
clock for time-banded reports, so ages land on exact band edges.
Action payloads are exact dicts and refusals assert their stable code
with the records left unchanged.
"""

from callline import actions_service_desk, records, reports_service_desk
from callline.actions import run_action
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS, run_report
from harness import ACTOR, refused, status_of

REGISTERED = (actions_service_desk, reports_service_desk)
AS_OF = "2026-04-10T12:00:00+00:00"
TICKET_PATH = {
    "assigned": ("assigned",),
    "in_progress": ("assigned", "in_progress"),
    "waiting": ("assigned", "in_progress", "waiting"),
    "resolved": ("assigned", "in_progress", "waiting", "resolved"),
    "closed": ("closed",),
}


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def report(store, name, **params):
    result = run_report(store, name, params)
    assert result["report"] == name
    assert result["row_count"] == len(result["rows"])
    return result


def rows(result):
    return result["rows"]


def tuples(result):
    return [tuple(row.values()) for row in result["rows"]]


def move(store, entity, code, target):
    return records.transition_record(store, entity, code, target, ACTOR)


def count(store, entity):
    return store.conn.execute(f"SELECT COUNT(*) FROM {entity}").fetchone()[0]


def agent(s, name):
    slug = name.lower().replace(" ", ".")
    return s.seed("agent", name=name, email=f"{slug}@desk.test", employee_no=f"E-{slug}")


def active_agent(store, s, name):
    who = agent(s, name)
    move(store, "agent", who["code"], "training")
    move(store, "agent", who["code"], "active")
    return who


def queue(s, name):
    return s.seed("queue", name=name)


def ticket(s, where, opened, due, priority="normal", who=None, subject="help", customer="C-1"):
    values = {
        "queue": where["id"],
        "opened_at": opened,
        "due_at": due,
        "priority": priority,
        "subject": subject,
        "customer_ref": customer,
    }
    if who is not None:
        values["agent"] = who["id"]
    return s.seed("ticket", **values)


def ticket_at(store, s, where, status, opened, due, **kwargs):
    made = ticket(s, where, opened, due, **kwargs)
    for target in TICKET_PATH.get(status, ()):
        move(store, "ticket", made["code"], target)
    return made


def escalation(store, s, on, who, level, raised, status="raised"):
    made = s.seed("escalation", ticket=on["id"], raised_by=who["id"], level=level, raised_at=raised)
    if status in ("acknowledged", "resolved"):
        move(store, "escalation", made["code"], "acknowledged")
    if status == "resolved":
        move(store, "escalation", made["code"], "resolved")
    return made


def callback_at(store, s, where, due, attempts=0, status="scheduled", phone="0100"):
    made = s.seed("callback", queue=where["id"], due_at=due, attempts=attempts, phone_number=phone)
    if status == "cancelled":
        move(store, "callback", made["code"], "cancelled")
        return made
    if status != "scheduled":
        move(store, "callback", made["code"], "due")
    if status in ("completed", "failed"):
        move(store, "callback", made["code"], status)
    return made


def call(s, where, talk=100, who=None, disposition=None, phone="0100"):
    values = {"queue": where["id"], "talk_seconds": talk, "caller_number": phone}
    if who is not None:
        values["agent"] = who["id"]
    if disposition is not None:
        values["disposition"] = disposition["id"]
    return s.seed("call", **values)


def completed_call(store, s, where, **kwargs):
    made = call(s, where, **kwargs)
    for target in ("ringing", "answered", "completed"):
        move(store, "call", made["code"], target)
    return made


def survey(store, s, who, score, received, status="received", on_call=None, comment=None):
    values = {"agent": who["id"], "score": score, "received_at": received}
    if on_call is not None:
        values["call"] = on_call["id"]
    if comment is not None:
        values["comment"] = comment
    made = s.seed("survey_response", **values)
    if status in ("reviewed", "actioned"):
        move(store, "survey_response", made["code"], "reviewed")
    if status == "actioned":
        move(store, "survey_response", made["code"], "actioned")
    return made


def interaction(store, s, where, channel, first=None, status="open", resolved=False):
    values = {"queue": where["id"], "channel": channel, "resolved": resolved}
    if first is not None:
        values["first_response_seconds"] = first
    made = s.seed("interaction", **values)
    if status in ("pending", "resolved", "closed"):
        move(store, "interaction", made["code"], "pending")
    if status in ("resolved", "closed"):
        move(store, "interaction", made["code"], "resolved")
    if status == "closed":
        move(store, "interaction", made["code"], "closed")
    return made


def test_service_desk_registration(store):
    assert REGISTERED[0] is actions_service_desk
    assert REGISTERED[1] is reports_service_desk
    names = [name for name, spec in REPORTS.items() if spec.group == "interactions"]
    assert "ticket_ageing_bands" in names
    assert "disposition_callback_debt_by_queue" in names
    for name in (
        "reopen_ticket",
        "escalate_overdue_ticket",
        "complete_callback_with_outcome",
        "assign_ticket_to_agent",
        "close_survey_actioned",
    ):
        assert ACTIONS[name].group == "interactions"


def test_ticket_ageing_sla_and_priority_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Age"), queue(s, "Beta Age")
    ada, ben = agent(s, "Ada Age"), agent(s, "Ben Age")
    ticket(s, alpha, "2026-04-10T11:00:00+00:00", "2026-04-10T13:00:00+00:00")
    ticket_at(
        store,
        s,
        alpha,
        "assigned",
        "2026-04-09T12:00:00+00:00",
        "2026-04-10T11:00:00+00:00",
        priority="high",
        who=ada,
    )
    ticket_at(
        store,
        s,
        alpha,
        "waiting",
        "2026-04-07T12:00:00+00:00",
        "2026-04-11T12:00:00+00:00",
        priority="urgent",
    )
    ticket_at(
        store,
        s,
        alpha,
        "in_progress",
        "2026-04-03T12:00:00+00:00",
        "2026-04-10T15:00:00+00:00",
        priority="urgent",
        who=ada,
    )
    finished = ticket_at(
        store,
        s,
        alpha,
        "resolved",
        "2026-04-01T12:00:00+00:00",
        "2026-04-02T12:00:00+00:00",
        who=ada,
    )
    ticket_at(
        store,
        s,
        alpha,
        "closed",
        "2026-04-02T12:00:00+00:00",
        "2026-04-03T12:00:00+00:00",
        priority="high",
    )
    ticket_at(
        store,
        s,
        beta,
        "assigned",
        "2026-04-08T12:00:00+00:00",
        "2026-04-10T08:00:00+00:00",
        who=ben,
    )
    ticket(s, beta, "2026-04-10T00:00:00+00:00", "2026-04-10T20:00:00+00:00", priority="low")
    risky = ticket_at(
        store,
        s,
        beta,
        "resolved",
        "2026-04-05T12:00:00+00:00",
        "2026-04-06T12:00:00+00:00",
        priority="urgent",
        who=ben,
    )
    escalation(store, s, finished, ada, 1, "2026-04-02T00:00:00+00:00", "resolved")
    escalation(store, s, risky, ben, 2, "2026-04-06T00:00:00+00:00")
    ageing = report(store, "ticket_ageing_bands", as_of=AS_OF)
    assert rows(ageing) == [
        {
            "queue": "Alpha Age",
            "open_tickets": 4,
            "fresh_under_1d": 1,
            "aged_1_to_3d": 1,
            "aged_3_to_7d": 1,
            "aged_over_7d": 1,
        },
        {
            "queue": "Beta Age",
            "open_tickets": 2,
            "fresh_under_1d": 1,
            "aged_1_to_3d": 1,
            "aged_3_to_7d": 0,
            "aged_over_7d": 0,
        },
    ]
    assert ageing["alerts"] == 1
    risk = report(store, "ticket_sla_breach_risk", as_of=AS_OF)
    assert rows(risk) == [
        {
            "queue": "Alpha Age",
            "open_tickets": 4,
            "overdue": 1,
            "due_within_4h": 2,
            "due_within_24h": 0,
            "due_later": 1,
            "at_risk_bp": 7500,
        },
        {
            "queue": "Beta Age",
            "open_tickets": 2,
            "overdue": 1,
            "due_within_4h": 0,
            "due_within_24h": 1,
            "due_later": 0,
            "at_risk_bp": 5000,
        },
    ]
    assert risk["alerts"] == 2
    priority = report(store, "ticket_overdue_by_priority", as_of=AS_OF)
    assert rows(priority) == [
        {"priority": "high", "open_tickets": 1, "overdue": 1, "overdue_bp": 10000},
        {"priority": "normal", "open_tickets": 2, "overdue": 1, "overdue_bp": 5000},
        {"priority": "low", "open_tickets": 1, "overdue": 0, "overdue_bp": 0},
        {"priority": "urgent", "open_tickets": 2, "overdue": 0, "overdue_bp": 0},
    ]
    assert priority["alerts"] == 2
    waiting = report(store, "ticket_waiting_queues")
    assert rows(waiting) == [
        {
            "queue": "Alpha Age",
            "active_tickets": 4,
            "waiting": 1,
            "in_progress": 1,
            "untouched": 1,
            "waiting_bp": 2500,
        },
        {
            "queue": "Beta Age",
            "active_tickets": 2,
            "waiting": 0,
            "in_progress": 0,
            "untouched": 1,
            "waiting_bp": 0,
        },
    ]
    assert waiting["alerts"] == 0
    unassigned = report(store, "ticket_unassigned_queues", as_of=AS_OF)
    assert rows(unassigned) == [
        {"queue": "Alpha Age", "unassigned": 2, "urgent_unassigned": 1, "oldest_age_hours": 72},
        {"queue": "Beta Age", "unassigned": 1, "urgent_unassigned": 0, "oldest_age_hours": 12},
    ]
    assert unassigned["alerts"] == 1
    resolution = report(store, "ticket_resolution_by_priority")
    assert rows(resolution) == [
        {"priority": "high", "tickets": 2, "finished": 1, "open_tickets": 1, "finished_bp": 5000},
        {"priority": "normal", "tickets": 3, "finished": 1, "open_tickets": 2, "finished_bp": 3333},
        {"priority": "urgent", "tickets": 3, "finished": 1, "open_tickets": 2, "finished_bp": 3333},
        {"priority": "low", "tickets": 1, "finished": 0, "open_tickets": 1, "finished_bp": 0},
    ]
    reopen = report(store, "ticket_reopen_risk_queues")
    assert rows(reopen) == [
        {
            "queue": "Beta Age",
            "finished_tickets": 1,
            "reopen_risk": 1,
            "open_escalations": 1,
            "reopen_risk_bp": 10000,
        },
        {
            "queue": "Alpha Age",
            "finished_tickets": 2,
            "reopen_risk": 0,
            "open_escalations": 0,
            "reopen_risk_bp": 0,
        },
    ]
    assert reopen["alerts"] == 1


def test_escalation_load_ageing_and_density_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Esc"), queue(s, "Beta Esc")
    ada, ben = agent(s, "Ada Esc"), agent(s, "Ben Esc")
    opened, due = "2026-04-01T09:00:00+00:00", "2026-04-20T09:00:00+00:00"
    a1, a2, a3, a4 = (ticket(s, alpha, opened, due) for _ in range(4))
    b1, _b2 = (ticket(s, beta, opened, due) for _ in range(2))
    escalation(store, s, a1, ada, 3, "2026-04-10T11:00:00+00:00")
    escalation(store, s, a1, ada, 1, "2026-04-09T12:00:00+00:00", "acknowledged")
    escalation(store, s, a2, ada, 2, "2026-04-06T12:00:00+00:00")
    escalation(store, s, a3, ada, 1, "2026-04-05T12:00:00+00:00", "resolved")
    escalation(store, s, b1, ben, 3, "2026-04-07T12:00:00+00:00")
    escalation(store, s, b1, ben, 2, "2026-04-10T00:00:00+00:00", "resolved")
    escalation(store, s, a4, ben, 2, "2026-04-08T12:00:00+00:00", "acknowledged")
    load = report(store, "escalation_load_by_agent")
    assert rows(load) == [
        {"agent": "Ada Esc", "raised": 4, "open_escalations": 3, "level3_open": 1, "resolved": 1},
        {"agent": "Ben Esc", "raised": 3, "open_escalations": 2, "level3_open": 1, "resolved": 1},
    ]
    assert load["alerts"] == 2
    ageing = report(store, "escalation_ageing_bands", as_of=AS_OF)
    assert rows(ageing) == [
        {
            "level": 1,
            "open_escalations": 1,
            "fresh_under_1d": 0,
            "aged_1_to_3d": 1,
            "aged_over_3d": 0,
        },
        {
            "level": 2,
            "open_escalations": 2,
            "fresh_under_1d": 0,
            "aged_1_to_3d": 1,
            "aged_over_3d": 1,
        },
        {
            "level": 3,
            "open_escalations": 2,
            "fresh_under_1d": 1,
            "aged_1_to_3d": 0,
            "aged_over_3d": 1,
        },
    ]
    assert ageing["alerts"] == 2
    density = report(store, "escalation_density_by_queue")
    assert rows(density) == [
        {
            "queue": "Alpha Esc",
            "tickets": 4,
            "escalated_tickets": 4,
            "escalations": 5,
            "escalations_per_100": 125,
        },
        {
            "queue": "Beta Esc",
            "tickets": 2,
            "escalated_tickets": 1,
            "escalations": 2,
            "escalations_per_100": 100,
        },
    ]
    assert density["alerts"] == 2


def test_callback_backlog_and_attempt_debt_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Cb"), queue(s, "Beta Cb")
    callback_at(store, s, alpha, "2026-04-09T12:00:00+00:00", attempts=0)
    callback_at(store, s, alpha, "2026-04-10T11:00:00+00:00", attempts=4, status="due")
    callback_at(store, s, alpha, AS_OF, attempts=2)
    callback_at(store, s, alpha, "2026-04-12T12:00:00+00:00", attempts=5)
    callback_at(store, s, alpha, "2026-04-01T12:00:00+00:00", attempts=3, status="completed")
    callback_at(store, s, alpha, "2026-04-01T12:00:00+00:00", attempts=1, status="cancelled")
    callback_at(store, s, beta, "2026-04-08T12:00:00+00:00", attempts=4, status="due")
    callback_at(store, s, beta, "2026-04-11T12:00:00+00:00", attempts=1)
    backlog = report(store, "callback_backlog_age", as_of=AS_OF)
    assert rows(backlog) == [
        {
            "queue": "Alpha Cb",
            "pending": 4,
            "overdue_over_1d": 1,
            "overdue_under_1d": 1,
            "due_within_1d": 1,
            "due_later": 1,
        },
        {
            "queue": "Beta Cb",
            "pending": 2,
            "overdue_over_1d": 1,
            "overdue_under_1d": 0,
            "due_within_1d": 0,
            "due_later": 1,
        },
    ]
    assert backlog["alerts"] == 2
    debt = report(store, "callback_attempt_debt")
    assert rows(debt) == [
        {
            "queue": "Alpha Cb",
            "pending": 4,
            "attempts_total": 11,
            "untouched": 1,
            "near_exhaustion": 2,
            "avg_attempts_x100": 275,
        },
        {
            "queue": "Beta Cb",
            "pending": 2,
            "attempts_total": 5,
            "untouched": 0,
            "near_exhaustion": 1,
            "avg_attempts_x100": 250,
        },
    ]
    assert debt["alerts"] == 2


def test_survey_promoter_bands_and_unactioned_reports(store, seeder):
    s = seeder
    ada, ben, cy = agent(s, "Ada Sur"), agent(s, "Ben Sur"), agent(s, "Cy Sur")
    survey(store, s, ada, 5, "2026-04-01T12:00:00+00:00", "actioned")
    survey(store, s, ada, 5, "2026-04-03T12:00:00+00:00")
    survey(store, s, ada, 4, "2026-04-09T12:00:00+00:00", "reviewed")
    survey(store, s, ada, 3, "2026-04-10T00:00:00+00:00")
    survey(store, s, ada, 1, "2026-04-02T12:00:00+00:00", "actioned")
    survey(store, s, ben, 5, "2026-04-02T12:00:00+00:00", "reviewed")
    survey(store, s, ben, 2, "2026-04-09T12:00:00+00:00")
    survey(store, s, ben, 2, "2026-04-08T12:00:00+00:00", "actioned")
    survey(store, s, ben, 4, "2026-04-10T11:00:00+00:00")
    for score in (1, 1, 1, 5):
        survey(store, s, cy, score, "2026-04-01T12:00:00+00:00", "actioned")
    balance = report(store, "survey_promoter_detractor_by_agent")
    assert tuples(balance) == [
        ("Ada Sur", 5, 2, 1, 2, 0),
        ("Ben Sur", 4, 1, 1, 2, -2500),
        ("Cy Sur", 4, 1, 0, 3, -5000),
    ]
    assert balance["alerts"] == 1
    bands = report(store, "survey_score_bands")
    assert tuples(bands) == [
        (5, 4, 3076, 2),
        (4, 2, 1538, 0),
        (3, 1, 769, 0),
        (2, 2, 1538, 1),
        (1, 4, 3076, 4),
    ]
    unactioned = report(store, "survey_unactioned_by_agent", as_of=AS_OF)
    assert tuples(unactioned) == [("Ada Sur", 3, 2, 1, 168), ("Ben Sur", 3, 2, 1, 192)]
    assert unactioned["alerts"] == 2


def test_first_response_and_interaction_resolution_reports(store, seeder):
    s = seeder
    alpha, beta = queue(s, "Alpha Fr"), queue(s, "Beta Fr")
    interaction(store, s, alpha, "chat", 30, "resolved", resolved=True)
    interaction(store, s, alpha, "chat", 90)
    interaction(store, s, beta, "chat", 400, "pending")
    interaction(store, s, alpha, "email", 60, "closed", resolved=True)
    interaction(store, s, beta, "email")
    interaction(store, s, beta, "sms", 301, "resolved")
    interaction(store, s, alpha, "social", None, "pending")
    bands = report(store, "first_response_bands_by_channel")
    assert tuples(bands) == [
        ("email", 2, 1, 1, 0, 0, 1, 5000),
        ("chat", 3, 3, 1, 1, 1, 0, 3333),
        ("sms", 1, 1, 0, 0, 1, 0, 0),
        ("social", 1, 0, 0, 0, 0, 1, 0),
    ]
    assert bands["alerts"] == 2
    by_queue = report(store, "first_response_by_queue")
    assert tuples(by_queue) == [
        ("Alpha Fr", 4, 3, 180, 6000, 90),
        ("Beta Fr", 3, 2, 701, 35050, 400),
    ]
    resolution = report(store, "interaction_resolution_by_channel")
    assert tuples(resolution) == [
        ("sms", 1, 0, 1, 0, 10000),
        ("email", 2, 1, 1, 1, 5000),
        ("chat", 3, 1, 1, 2, 3333),
        ("social", 1, 0, 0, 1, 0),
    ]


def test_agent_ticket_call_load_report(store, seeder):
    s = seeder
    where = queue(s, "Load Q")
    ada, ben, cy, dan = (agent(s, n) for n in ("Ada Load", "Ben Load", "Cy Load", "Dan Load"))
    agent(s, "Eve Load")
    opened, due = "2026-04-09T09:00:00+00:00", "2026-04-20T09:00:00+00:00"
    ticket(s, where, opened, due, priority="urgent", who=ada)
    ticket(s, where, opened, due, who=ada)
    ticket(s, where, opened, due, who=ada)
    ticket_at(store, s, where, "resolved", opened, due, who=ada)
    ticket(s, where, opened, due, priority="urgent", who=ben)
    ticket(s, where, opened, due, who=cy)
    ticket(s, where, opened, due, who=cy)
    completed_call(store, s, where, talk=100, who=ada)
    completed_call(store, s, where, talk=200, who=ada)
    call(s, where, talk=999, who=ada)
    for _ in range(4):
        completed_call(store, s, where, talk=50, who=ben)
    dropped = call(s, where, talk=0, who=cy)
    move(store, "call", dropped["code"], "abandoned")
    completed_call(store, s, where, talk=70, who=dan)
    load = report(store, "agent_ticket_call_load")
    assert tuples(load) == [
        ("Ada Load", 3, 1, 2, 300, 1500),
        ("Cy Load", 2, 0, 0, 0, None),
        ("Ben Load", 1, 1, 4, 200, 250),
        ("Dan Load", 0, 0, 1, 70, 0),
    ]
    assert load["alerts"] == 0


def test_disposition_callback_debt_report(store, seeder):
    s = seeder
    alpha, beta, gamma = queue(s, "Alpha Debt"), queue(s, "Beta Debt"), queue(s, "Gamma Debt")
    queue(s, "Delta Debt")
    owing = s.seed("disposition", name="Owing Debt", requires_callback=True)
    sale = s.seed("disposition", name="Sale Debt", counts_as_sale=True)
    plain = s.seed("disposition", name="Plain Debt")
    for _ in range(3):
        completed_call(store, s, alpha, disposition=owing)
    completed_call(store, s, alpha, disposition=sale)
    completed_call(store, s, alpha, disposition=plain)
    call(s, alpha, disposition=owing)
    callback_at(store, s, alpha, "2026-04-11T09:00:00+00:00")
    callback_at(store, s, alpha, "2026-04-01T09:00:00+00:00", status="completed")
    completed_call(store, s, beta, disposition=owing)
    completed_call(store, s, beta, disposition=sale)
    completed_call(store, s, beta, disposition=sale)
    for _ in range(3):
        callback_at(store, s, beta, "2026-04-11T09:00:00+00:00")
    for _ in range(2):
        callback_at(store, s, gamma, "2026-04-11T09:00:00+00:00")
    debt = report(store, "disposition_callback_debt_by_queue")
    assert tuples(debt) == [
        ("Alpha Debt", 3, 1, 1, 2),
        ("Beta Debt", 1, 2, 3, -2),
        ("Gamma Debt", 0, 0, 2, -2),
    ]
    assert debt["alerts"] == 1


def test_service_desk_reports_empty_quiet(store):
    timed = (
        "ticket_ageing_bands",
        "ticket_sla_breach_risk",
        "ticket_overdue_by_priority",
        "ticket_unassigned_queues",
        "escalation_ageing_bands",
        "callback_backlog_age",
        "survey_unactioned_by_agent",
    )
    plain = (
        "ticket_waiting_queues",
        "ticket_resolution_by_priority",
        "ticket_reopen_risk_queues",
        "escalation_load_by_agent",
        "escalation_density_by_queue",
        "callback_attempt_debt",
        "survey_promoter_detractor_by_agent",
        "survey_score_bands",
        "first_response_bands_by_channel",
        "first_response_by_queue",
        "interaction_resolution_by_channel",
        "agent_ticket_call_load",
        "disposition_callback_debt_by_queue",
    )
    assert len(timed) + len(plain) == 20
    for name in timed:
        result = report(store, name, as_of=AS_OF)
        assert (result["rows"], result["alerts"]) == ([], 0), name
    for name in plain:
        result = report(store, name)
        assert (result["rows"], result["alerts"]) == ([], 0), name


def test_reopen_ticket_action_and_refusals(store, seeder):
    s = seeder
    where = queue(s, "Reopen Q")
    ada = agent(s, "Ada Reopen")
    live = ticket(s, where, "2026-04-01T09:00:00+00:00", "2026-04-02T09:00:00+00:00")
    refused(
        "ticket_not_finished",
        act,
        store,
        "reopen_ticket",
        ticket=live["code"],
        opened_at="2026-04-10T09:00:00+00:00",
        due_at="2026-04-11T09:00:00+00:00",
        reason="still broken",
    )
    assert count(store, "ticket") == 1
    done = ticket_at(
        store,
        s,
        where,
        "resolved",
        "2026-04-01T09:00:00+00:00",
        "2026-04-02T09:00:00+00:00",
        priority="high",
        who=ada,
        subject="printer jam",
        customer="C-9",
    )
    refused(
        "reopen_due_before_opened",
        act,
        store,
        "reopen_ticket",
        ticket=done["code"],
        opened_at="2026-04-11T09:00:00+00:00",
        due_at="2026-04-10T09:00:00+00:00",
        reason="still broken",
    )
    assert count(store, "ticket") == 2
    result = act(
        store,
        "reopen_ticket",
        ticket=done["code"],
        opened_at="2026-04-10T09:00:00+00:00",
        due_at="2026-04-11T09:00:00+00:00",
        reason="still broken",
    )
    successor = records.get_record(store, "ticket", result["ticket"])
    assert result == {
        "ticket": successor["code"],
        "reopened_from": done["code"],
        "status": "assigned",
        "priority": "high",
    }
    assert (successor["subject"], successor["customer_ref"], successor["agent"]) == (
        "Reopened: printer jam",
        "C-9",
        ada["id"],
    )
    assert status_of(store, "ticket", done["code"]) == "resolved"
    refused(
        "reopen_already_open",
        act,
        store,
        "reopen_ticket",
        ticket=done["code"],
        opened_at="2026-04-10T10:00:00+00:00",
        due_at="2026-04-11T10:00:00+00:00",
        reason="again",
    )
    assert count(store, "ticket") == 3


def test_escalate_overdue_ticket_action_and_refusals(store, seeder):
    s = seeder
    where = queue(s, "Overdue Q")
    ada = agent(s, "Ada Overdue")
    early = ticket(s, where, "2026-04-09T09:00:00+00:00", "2026-04-12T09:00:00+00:00")
    refused(
        "ticket_not_overdue",
        act,
        store,
        "escalate_overdue_ticket",
        ticket=early["code"],
        raised_by=ada["code"],
        level=1,
        reason="late",
        raised_at="2026-04-10T09:00:00+00:00",
    )
    late = ticket(s, where, "2026-04-08T09:00:00+00:00", "2026-04-09T09:00:00+00:00")
    result = act(
        store,
        "escalate_overdue_ticket",
        ticket=late["code"],
        raised_by=ada["code"],
        level=2,
        reason="late",
        raised_at="2026-04-10T09:00:00+00:00",
    )
    assert result == {
        "escalation": records.get_record(store, "escalation", result["escalation"])["code"],
        "ticket": late["code"],
        "level": 2,
        "status": "raised",
    }
    for level in (1, 2):
        refused(
            "escalation_already_open",
            act,
            store,
            "escalate_overdue_ticket",
            ticket=late["code"],
            raised_by=ada["code"],
            level=level,
            reason="late",
            raised_at="2026-04-10T10:00:00+00:00",
        )
    assert count(store, "escalation") == 1
    higher = act(
        store,
        "escalate_overdue_ticket",
        ticket=late["code"],
        raised_by=ada["code"],
        level=3,
        reason="still late",
        raised_at="2026-04-10T11:00:00+00:00",
    )
    assert (higher["level"], higher["status"]) == (3, "raised")
    finished = ticket_at(
        store,
        s,
        where,
        "closed",
        "2026-04-01T09:00:00+00:00",
        "2026-04-02T09:00:00+00:00",
    )
    refused(
        "ticket_finished",
        act,
        store,
        "escalate_overdue_ticket",
        ticket=finished["code"],
        raised_by=ada["code"],
        level=1,
        reason="late",
        raised_at="2026-04-10T09:00:00+00:00",
    )
    assert count(store, "escalation") == 2
