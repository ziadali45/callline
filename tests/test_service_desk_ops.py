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


def agent(seeder, name):
    slug = name.lower().replace(" ", ".")
    return seeder.seed("agent", name=name, email=f"{slug}@desk.test", employee_no=f"E-{slug}")


def active_agent(store, seeder, name):
    who = agent(seeder, name)
    move(store, "agent", who["code"], "training")
    move(store, "agent", who["code"], "active")
    return who


def queue(seeder, name):
    return seeder.seed("queue", name=name)


def ticket(seeder, where, opened, due, priority="normal", who=None, subject="help", customer="C-1"):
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
    return seeder.seed("ticket", **values)


def ticket_at(store, seeder, where, status, opened, due, **kwargs):
    made = ticket(seeder, where, opened, due, **kwargs)
    for target in TICKET_PATH.get(status, ()):
        move(store, "ticket", made["code"], target)
    return made


def escalation(store, seeder, on, who, level, raised, status="raised"):
    made = seeder.seed(
        "escalation", ticket=on["id"], raised_by=who["id"], level=level, raised_at=raised
    )
    if status in ("acknowledged", "resolved"):
        move(store, "escalation", made["code"], "acknowledged")
    if status == "resolved":
        move(store, "escalation", made["code"], "resolved")
    return made


def callback_at(store, seeder, where, due, attempts=0, status="scheduled", phone="0100"):
    made = seeder.seed(
        "callback", queue=where["id"], due_at=due, attempts=attempts, phone_number=phone
    )
    if status == "cancelled":
        move(store, "callback", made["code"], "cancelled")
        return made
    if status != "scheduled":
        move(store, "callback", made["code"], "due")
    if status in ("completed", "failed"):
        move(store, "callback", made["code"], status)
    return made


def call(seeder, where, talk=100, who=None, disposition=None, phone="0100"):
    values = {"queue": where["id"], "talk_seconds": talk, "caller_number": phone}
    if who is not None:
        values["agent"] = who["id"]
    if disposition is not None:
        values["disposition"] = disposition["id"]
    return seeder.seed("call", **values)


def completed_call(store, seeder, where, **kwargs):
    made = call(seeder, where, **kwargs)
    for target in ("ringing", "answered", "completed"):
        move(store, "call", made["code"], target)
    return made


def survey(store, seeder, who, score, received, status="received", on_call=None, comment=None):
    values = {"agent": who["id"], "score": score, "received_at": received}
    if on_call is not None:
        values["call"] = on_call["id"]
    if comment is not None:
        values["comment"] = comment
    made = seeder.seed("survey_response", **values)
    if status in ("reviewed", "actioned"):
        move(store, "survey_response", made["code"], "reviewed")
    if status == "actioned":
        move(store, "survey_response", made["code"], "actioned")
    return made


def interaction(store, seeder, where, channel, first=None, status="open", resolved=False):
    values = {"queue": where["id"], "channel": channel, "resolved": resolved}
    if first is not None:
        values["first_response_seconds"] = first
    made = seeder.seed("interaction", **values)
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
    alpha, beta = queue(seeder, "Alpha Age"), queue(seeder, "Beta Age")
    ada, ben = agent(seeder, "Ada Age"), agent(seeder, "Ben Age")
    ticket(seeder, alpha, "2026-04-10T11:00:00+00:00", "2026-04-10T13:00:00+00:00")
    ticket_at(
        store,
        seeder,
        alpha,
        "assigned",
        "2026-04-09T12:00:00+00:00",
        "2026-04-10T11:00:00+00:00",
        priority="high",
        who=ada,
    )
    ticket_at(
        store,
        seeder,
        alpha,
        "waiting",
        "2026-04-07T12:00:00+00:00",
        "2026-04-11T12:00:00+00:00",
        priority="urgent",
    )
    ticket_at(
        store,
        seeder,
        alpha,
        "in_progress",
        "2026-04-03T12:00:00+00:00",
        "2026-04-10T15:00:00+00:00",
        priority="urgent",
        who=ada,
    )
    finished = ticket_at(
        store,
        seeder,
        alpha,
        "resolved",
        "2026-04-01T12:00:00+00:00",
        "2026-04-02T12:00:00+00:00",
        who=ada,
    )
    ticket_at(
        store,
        seeder,
        alpha,
        "closed",
        "2026-04-02T12:00:00+00:00",
        "2026-04-03T12:00:00+00:00",
        priority="high",
    )
    ticket_at(
        store,
        seeder,
        beta,
        "assigned",
        "2026-04-08T12:00:00+00:00",
        "2026-04-10T08:00:00+00:00",
        who=ben,
    )
    ticket(seeder, beta, "2026-04-10T00:00:00+00:00", "2026-04-10T20:00:00+00:00", priority="low")
    risky = ticket_at(
        store,
        seeder,
        beta,
        "resolved",
        "2026-04-05T12:00:00+00:00",
        "2026-04-06T12:00:00+00:00",
        priority="urgent",
        who=ben,
    )
    escalation(store, seeder, finished, ada, 1, "2026-04-02T00:00:00+00:00", "resolved")
    escalation(store, seeder, risky, ben, 2, "2026-04-06T00:00:00+00:00")
    ageing = report(store, "ticket_ageing_bands", as_of=AS_OF)
    assert tuples(ageing) == [("Alpha Age", 4, 1, 1, 1, 1), ("Beta Age", 2, 1, 1, 0, 0)]
    assert ageing["alerts"] == 1
    risk = report(store, "ticket_sla_breach_risk", as_of=AS_OF)
    assert tuples(risk) == [("Alpha Age", 4, 1, 2, 0, 1, 7500), ("Beta Age", 2, 1, 0, 1, 0, 5000)]
    assert risk["alerts"] == 2
    priority = report(store, "ticket_overdue_by_priority", as_of=AS_OF)
    assert tuples(priority) == [
        ("high", 1, 1, 10000),
        ("normal", 2, 1, 5000),
        ("low", 1, 0, 0),
        ("urgent", 2, 0, 0),
    ]
    assert priority["alerts"] == 2
    waiting = report(store, "ticket_waiting_queues")
    assert tuples(waiting) == [("Alpha Age", 4, 1, 1, 1, 2500), ("Beta Age", 2, 0, 0, 1, 0)]
    assert waiting["alerts"] == 0
    unassigned = report(store, "ticket_unassigned_queues", as_of=AS_OF)
    assert tuples(unassigned) == [("Alpha Age", 2, 1, 72), ("Beta Age", 1, 0, 12)]
    assert unassigned["alerts"] == 1
    resolution = report(store, "ticket_resolution_by_priority")
    assert tuples(resolution) == [
        ("high", 2, 1, 1, 5000),
        ("normal", 3, 1, 2, 3333),
        ("urgent", 3, 1, 2, 3333),
        ("low", 1, 0, 1, 0),
    ]
    reopen = report(store, "ticket_reopen_risk_queues")
    assert tuples(reopen) == [("Beta Age", 1, 1, 1, 10000), ("Alpha Age", 2, 0, 0, 0)]
    assert reopen["alerts"] == 1


def test_escalation_load_ageing_and_density_reports(store, seeder):
    alpha, beta = queue(seeder, "Alpha Esc"), queue(seeder, "Beta Esc")
    ada, ben = agent(seeder, "Ada Esc"), agent(seeder, "Ben Esc")
    opened, due = "2026-04-01T09:00:00+00:00", "2026-04-20T09:00:00+00:00"
    a1, a2, a3, a4 = (ticket(seeder, alpha, opened, due) for _ in range(4))
    b1, _b2 = (ticket(seeder, beta, opened, due) for _ in range(2))
    escalation(store, seeder, a1, ada, 3, "2026-04-10T11:00:00+00:00")
    escalation(store, seeder, a1, ada, 1, "2026-04-09T12:00:00+00:00", "acknowledged")
    escalation(store, seeder, a2, ada, 2, "2026-04-06T12:00:00+00:00")
    escalation(store, seeder, a3, ada, 1, "2026-04-05T12:00:00+00:00", "resolved")
    escalation(store, seeder, b1, ben, 3, "2026-04-07T12:00:00+00:00")
    escalation(store, seeder, b1, ben, 2, "2026-04-10T00:00:00+00:00", "resolved")
    escalation(store, seeder, a4, ben, 2, "2026-04-08T12:00:00+00:00", "acknowledged")
    load = report(store, "escalation_load_by_agent")
    assert tuples(load) == [("Ada Esc", 4, 3, 1, 1), ("Ben Esc", 3, 2, 1, 1)]
    assert load["alerts"] == 2
    ageing = report(store, "escalation_ageing_bands", as_of=AS_OF)
    assert tuples(ageing) == [(1, 1, 0, 1, 0), (2, 2, 0, 1, 1), (3, 2, 1, 0, 1)]
    assert ageing["alerts"] == 2
    density = report(store, "escalation_density_by_queue")
    assert tuples(density) == [("Alpha Esc", 4, 4, 5, 125), ("Beta Esc", 2, 1, 2, 100)]
    assert density["alerts"] == 2


def test_callback_backlog_and_attempt_debt_reports(store, seeder):
    alpha, beta = queue(seeder, "Alpha Cb"), queue(seeder, "Beta Cb")
    callback_at(store, seeder, alpha, "2026-04-09T12:00:00+00:00", attempts=0)
    callback_at(store, seeder, alpha, "2026-04-10T11:00:00+00:00", attempts=4, status="due")
    callback_at(store, seeder, alpha, AS_OF, attempts=2)
    callback_at(store, seeder, alpha, "2026-04-12T12:00:00+00:00", attempts=5)
    callback_at(store, seeder, alpha, "2026-04-01T12:00:00+00:00", attempts=3, status="completed")
    callback_at(store, seeder, alpha, "2026-04-01T12:00:00+00:00", attempts=1, status="cancelled")
    callback_at(store, seeder, beta, "2026-04-08T12:00:00+00:00", attempts=4, status="due")
    callback_at(store, seeder, beta, "2026-04-11T12:00:00+00:00", attempts=1)
    backlog = report(store, "callback_backlog_age", as_of=AS_OF)
    assert tuples(backlog) == [("Alpha Cb", 4, 1, 1, 1, 1), ("Beta Cb", 2, 1, 0, 0, 1)]
    assert backlog["alerts"] == 2
    debt = report(store, "callback_attempt_debt")
    assert tuples(debt) == [("Alpha Cb", 4, 11, 1, 2, 275), ("Beta Cb", 2, 5, 0, 1, 250)]
    assert debt["alerts"] == 2


def test_survey_promoter_bands_and_unactioned_reports(store, seeder):
    ada, ben, cy = agent(seeder, "Ada Sur"), agent(seeder, "Ben Sur"), agent(seeder, "Cy Sur")
    survey(store, seeder, ada, 5, "2026-04-01T12:00:00+00:00", "actioned")
    survey(store, seeder, ada, 5, "2026-04-03T12:00:00+00:00")
    survey(store, seeder, ada, 4, "2026-04-09T12:00:00+00:00", "reviewed")
    survey(store, seeder, ada, 3, "2026-04-10T00:00:00+00:00")
    survey(store, seeder, ada, 1, "2026-04-02T12:00:00+00:00", "actioned")
    survey(store, seeder, ben, 5, "2026-04-02T12:00:00+00:00", "reviewed")
    survey(store, seeder, ben, 2, "2026-04-09T12:00:00+00:00")
    survey(store, seeder, ben, 2, "2026-04-08T12:00:00+00:00", "actioned")
    survey(store, seeder, ben, 4, "2026-04-10T11:00:00+00:00")
    for score in (1, 1, 1, 5):
        survey(store, seeder, cy, score, "2026-04-01T12:00:00+00:00", "actioned")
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
    alpha, beta = queue(seeder, "Alpha Fr"), queue(seeder, "Beta Fr")
    interaction(store, seeder, alpha, "chat", 30, "resolved", resolved=True)
    interaction(store, seeder, alpha, "chat", 90)
    interaction(store, seeder, beta, "chat", 400, "pending")
    interaction(store, seeder, alpha, "email", 60, "closed", resolved=True)
    interaction(store, seeder, beta, "email")
    interaction(store, seeder, beta, "sms", 301, "resolved")
    interaction(store, seeder, alpha, "social", None, "pending")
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
    where = queue(seeder, "Load Q")
    ada, ben, cy, dan = (agent(seeder, n) for n in ("Ada Load", "Ben Load", "Cy Load", "Dan Load"))
    agent(seeder, "Eve Load")
    opened, due = "2026-04-09T09:00:00+00:00", "2026-04-20T09:00:00+00:00"
    ticket(seeder, where, opened, due, priority="urgent", who=ada)
    ticket(seeder, where, opened, due, who=ada)
    ticket(seeder, where, opened, due, who=ada)
    ticket_at(store, seeder, where, "resolved", opened, due, who=ada)
    ticket(seeder, where, opened, due, priority="urgent", who=ben)
    ticket(seeder, where, opened, due, who=cy)
    ticket(seeder, where, opened, due, who=cy)
    completed_call(store, seeder, where, talk=100, who=ada)
    completed_call(store, seeder, where, talk=200, who=ada)
    call(seeder, where, talk=999, who=ada)
    for _ in range(4):
        completed_call(store, seeder, where, talk=50, who=ben)
    dropped = call(seeder, where, talk=0, who=cy)
    move(store, "call", dropped["code"], "abandoned")
    completed_call(store, seeder, where, talk=70, who=dan)
    load = report(store, "agent_ticket_call_load")
    assert tuples(load) == [
        ("Ada Load", 3, 1, 2, 300, 1500),
        ("Cy Load", 2, 0, 0, 0, None),
        ("Ben Load", 1, 1, 4, 200, 250),
        ("Dan Load", 0, 0, 1, 70, 0),
    ]
    assert load["alerts"] == 0


def test_disposition_callback_debt_report(store, seeder):
    alpha, beta, gamma = (
        queue(seeder, "Alpha Debt"),
        queue(seeder, "Beta Debt"),
        queue(seeder, "Gamma Debt"),
    )
    queue(seeder, "Delta Debt")
    owing = seeder.seed("disposition", name="Owing Debt", requires_callback=True)
    sale = seeder.seed("disposition", name="Sale Debt", counts_as_sale=True)
    plain = seeder.seed("disposition", name="Plain Debt")
    for _ in range(3):
        completed_call(store, seeder, alpha, disposition=owing)
    completed_call(store, seeder, alpha, disposition=sale)
    completed_call(store, seeder, alpha, disposition=plain)
    call(seeder, alpha, disposition=owing)
    callback_at(store, seeder, alpha, "2026-04-11T09:00:00+00:00")
    callback_at(store, seeder, alpha, "2026-04-01T09:00:00+00:00", status="completed")
    completed_call(store, seeder, beta, disposition=owing)
    completed_call(store, seeder, beta, disposition=sale)
    completed_call(store, seeder, beta, disposition=sale)
    for _ in range(3):
        callback_at(store, seeder, beta, "2026-04-11T09:00:00+00:00")
    for _ in range(2):
        callback_at(store, seeder, gamma, "2026-04-11T09:00:00+00:00")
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
    where = queue(seeder, "Reopen Q")
    ada = agent(seeder, "Ada Reopen")
    live = ticket(seeder, where, "2026-04-01T09:00:00+00:00", "2026-04-02T09:00:00+00:00")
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
        seeder,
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
    where = queue(seeder, "Overdue Q")
    ada = agent(seeder, "Ada Overdue")
    early = ticket(seeder, where, "2026-04-09T09:00:00+00:00", "2026-04-12T09:00:00+00:00")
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
    late = ticket(seeder, where, "2026-04-08T09:00:00+00:00", "2026-04-09T09:00:00+00:00")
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
        seeder,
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


def test_complete_callback_with_outcome_action_and_refusals(store, seeder):
    where = queue(seeder, "Outcome Q")
    first = callback_at(store, seeder, where, "2026-04-10T09:00:00+00:00", attempts=2)
    result = act(
        store,
        "complete_callback_with_outcome",
        callback=first["code"],
        outcome="completed",
        reason="reached",
    )
    assert result == {
        "callback": first["code"],
        "status": "completed",
        "attempts": 3,
        "outcome": "completed",
    }
    refused(
        "callback_closed",
        act,
        store,
        "complete_callback_with_outcome",
        callback=first["code"],
        outcome="failed",
        reason="again",
    )
    second = callback_at(
        store, seeder, where, "2026-04-10T09:00:00+00:00", attempts=4, status="due"
    )
    result = act(
        store,
        "complete_callback_with_outcome",
        callback=second["code"],
        outcome="failed",
        reason="no answer",
    )
    assert result == {
        "callback": second["code"],
        "status": "failed",
        "attempts": 5,
        "outcome": "failed",
    }
    spent = callback_at(store, seeder, where, "2026-04-10T09:00:00+00:00", attempts=5)
    refused(
        "callback_attempts_exhausted",
        act,
        store,
        "complete_callback_with_outcome",
        callback=spent["code"],
        outcome="completed",
        reason="retry",
    )
    left = records.get_record(store, "callback", spent["code"])
    assert (left["status"], left["attempts"]) == ("scheduled", 5)
    cancelled = callback_at(store, seeder, where, "2026-04-10T09:00:00+00:00", status="cancelled")
    refused(
        "callback_closed",
        act,
        store,
        "complete_callback_with_outcome",
        callback=cancelled["code"],
        outcome="completed",
        reason="retry",
    )
    assert status_of(store, "callback", cancelled["code"]) == "cancelled"


def test_assign_ticket_to_agent_skill_guard(store, seeder):
    where = queue(seeder, "Skill Q")
    ada = active_agent(store, seeder, "Ada Skill")
    rookie = agent(seeder, "Ben Skill")
    billing = seeder.seed("skill", name="Billing Skill")
    tech = seeder.seed("skill", name="Tech Skill")
    legacy = seeder.seed("skill", name="Legacy Skill")
    seeder.seed("queue_skill", queue=where["id"], skill=billing["id"], minimum_level=3, weight=50)
    seeder.seed("queue_skill", queue=where["id"], skill=tech["id"], minimum_level=2, weight=50)
    retired = seeder.seed(
        "queue_skill", queue=where["id"], skill=legacy["id"], minimum_level=5, weight=10
    )
    move(store, "queue_skill", retired["code"], "retired")
    seeder.seed("agent_skill", agent=ada["id"], skill=billing["id"], level=3)
    weak = seeder.seed("agent_skill", agent=ada["id"], skill=tech["id"], level=1)
    made = ticket(seeder, where, "2026-04-09T09:00:00+00:00", "2026-04-12T09:00:00+00:00")
    refused(
        "agent_skill_gap",
        act,
        store,
        "assign_ticket_to_agent",
        ticket=made["code"],
        agent=ada["code"],
    )
    left = records.get_record(store, "ticket", made["code"])
    assert (left["status"], left["agent"]) == ("open", None)
    refused(
        "agent_not_active",
        act,
        store,
        "assign_ticket_to_agent",
        ticket=made["code"],
        agent=rookie["code"],
    )
    records.update_record(store, "agent_skill", weak["code"], {"level": 2}, ACTOR)
    result = act(store, "assign_ticket_to_agent", ticket=made["code"], agent=ada["code"])
    assert result == {
        "ticket": made["code"],
        "agent": ada["code"],
        "status": "assigned",
        "queue_skills_checked": 2,
    }
    finished = ticket_at(
        store,
        seeder,
        where,
        "closed",
        "2026-04-01T09:00:00+00:00",
        "2026-04-02T09:00:00+00:00",
    )
    refused(
        "ticket_finished",
        act,
        store,
        "assign_ticket_to_agent",
        ticket=finished["code"],
        agent=ada["code"],
    )
    assert records.get_record(store, "ticket", finished["code"])["agent"] is None


def test_close_survey_actioned_detractor_followup(store, seeder):
    where = queue(seeder, "Survey Q")
    ada = agent(seeder, "Ada Survey")
    happy = survey(store, seeder, ada, 5, "2026-04-09T09:00:00+00:00")
    result = act(
        store,
        "close_survey_actioned",
        survey=happy["code"],
        followup_due="2026-04-12T09:00:00+00:00",
    )
    assert result == {
        "survey": happy["code"],
        "status": "actioned",
        "score": 5,
        "callback": "",
    }
    assert count(store, "callback") == 0
    refused(
        "survey_already_actioned",
        act,
        store,
        "close_survey_actioned",
        survey=happy["code"],
        followup_due="2026-04-12T09:00:00+00:00",
    )
    silent = survey(store, seeder, ada, 1, "2026-04-09T09:00:00+00:00")
    refused(
        "detractor_comment_missing",
        act,
        store,
        "close_survey_actioned",
        survey=silent["code"],
        followup_due="2026-04-12T09:00:00+00:00",
    )
    orphan = survey(store, seeder, ada, 2, "2026-04-09T09:00:00+00:00", comment="poor")
    refused(
        "survey_call_missing",
        act,
        store,
        "close_survey_actioned",
        survey=orphan["code"],
        followup_due="2026-04-12T09:00:00+00:00",
    )
    assert count(store, "callback") == 0
    assert status_of(store, "survey_response", orphan["code"]) == "received"
    on_call = completed_call(store, seeder, where, who=ada, phone="0777")
    angry = survey(
        store,
        seeder,
        ada,
        2,
        "2026-04-09T10:00:00+00:00",
        "reviewed",
        on_call=on_call,
        comment="kept waiting",
    )
    result = act(
        store,
        "close_survey_actioned",
        survey=angry["code"],
        followup_due="2026-04-12T09:00:00+00:00",
    )
    booked = records.get_record(store, "callback", result["callback"])
    assert result == {
        "survey": angry["code"],
        "status": "actioned",
        "score": 2,
        "callback": booked["code"],
    }
    assert (
        booked["queue"],
        booked["agent"],
        booked["phone_number"],
        booked["attempts"],
        booked["due_at"],
        booked["reason"],
        booked["status"],
    ) == (
        where["id"],
        ada["id"],
        "0777",
        0,
        "2026-04-12T09:00:00+00:00",
        f"Survey follow-up {angry['code']}",
        "scheduled",
    )
