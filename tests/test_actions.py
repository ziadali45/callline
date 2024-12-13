import pytest

from callline import records
from callline.errors import CalllineError
from harness import ACTOR, act, refusals
from harness import status_of as status


def test_unknown_action_refused(store):
    with pytest.raises(CalllineError) as caught:
        act(store, "no_such_action")
    assert caught.value.code == "unknown_action"


def test_missing_param_refused(store):
    with pytest.raises(CalllineError) as caught:
        act(store, "approve_leave")
    assert caught.value.code == "missing_param"


def test_leave_approve_and_reject(store, seeder):
    leave = seeder.seed("leave_request")
    result = act(store, "approve_leave", leave=leave["code"])
    assert result["days"] == leave["days"]
    assert status(store, "leave_request", leave["code"]) == "approved"
    other = seeder.seed("leave_request")
    act(store, "reject_leave", leave=other["code"], reason="cover")
    assert status(store, "leave_request", other["code"]) == "rejected"


def test_overtime_and_expense_approve(store, seeder):
    request = seeder.seed("overtime_request")
    act(store, "approve_overtime", request=request["code"])
    assert status(store, "overtime_request", request["code"]) == "approved"
    claim = seeder.seed("expense_claim")
    result = act(store, "approve_expense", claim=claim["code"])
    assert result["amount"] == claim["amount"]


def test_swap_reassigns_shift(store, seeder):
    shift0 = seeder.seed("shift")
    cover = seeder.seed("agent")
    swap = seeder.seed(
        "shift_swap", shift=shift0["id"], requester=shift0["agent"], cover=cover["id"]
    )
    act(store, "approve_swap", swap=swap["code"])
    shift = records.get_record(store, "shift", swap["shift"])
    assert shift["agent"] == swap["cover"]
    assert status(store, "shift_swap", swap["code"]) == "completed"


def test_publish_roster(store, seeder):
    entry = seeder.seed("roster_entry")
    result = act(store, "publish_roster", work_date=entry["work_date"])
    assert len(result["published"]) >= 1
    assert status(store, "roster_entry", entry["code"]) == "published"


def test_coaching_and_qa(store, seeder):
    session = seeder.seed("coaching_session")
    act(
        store,
        "complete_coaching_with_outcome",
        session=session["code"],
        outcome="improved",
        completed_at="2026-01-20 10:00",
    )
    assert status(store, "coaching_session", session["code"]) == "completed"
    evaluation = seeder.seed("qa_evaluation")
    records.transition_record(store, "qa_evaluation", evaluation["code"], "submitted", ACTOR)
    records.transition_record(store, "qa_evaluation", evaluation["code"], "calibrated", ACTOR)
    result = act(store, "finalise_qa", evaluation=evaluation["code"])
    assert result["score"] == evaluation["score"]


def test_enrol_and_certify(store, seeder):
    course = seeder.seed("training_course")
    agent = seeder.seed("agent")
    result = act(
        store, "enrol_agent", course=course["code"], agent=agent["code"], enrolled_on="2026-01-10"
    )
    assert result["enrollment"].startswith("TRE-")
    skill = seeder.seed("skill")
    result = act(
        store,
        "certify_skill",
        agent=agent["code"],
        skill=skill["code"],
        level=4,
        certified_on="2026-01-11",
    )
    assert result["agent_skill"].startswith("ASK-")


def test_record_absence_and_move_team(store, seeder):
    agent = seeder.seed("agent")
    result = act(
        store, "record_absence", agent=agent["code"], absence_date="2026-01-12", kind="sick"
    )
    assert result["absence"].startswith("ABS-")
    team = seeder.seed("team")
    result = act(
        store, "move_agent_team", agent=agent["code"], team=team["code"], joined_on="2026-01-13"
    )
    assert result["member"].startswith("TMB-")


def test_ticket_flow(store, seeder):
    ticket = seeder.seed("ticket")
    agent = seeder.seed("agent")
    records.transition_record(store, "agent", agent["code"], "training", ACTOR)
    records.transition_record(store, "agent", agent["code"], "active", ACTOR)
    act(store, "assign_ticket_to_agent", ticket=ticket["code"], agent=agent["code"])
    assert status(store, "ticket", ticket["code"]) == "assigned"
    result = act(
        store,
        "escalate_overdue_ticket",
        ticket=ticket["code"],
        raised_by=agent["code"],
        level=2,
        reason="sla",
        raised_at="2026-01-17 09:00",
    )
    assert result["escalation"].startswith("ESC-")
    act(store, "close_ticket", ticket=ticket["code"], reason="done")
    assert status(store, "ticket", ticket["code"]) == "closed"


def test_callback_and_campaign(store, seeder):
    callback = seeder.seed("callback")
    records.transition_record(store, "callback", callback["code"], "due", ACTOR)
    act(
        store,
        "complete_callback_with_outcome",
        callback=callback["code"],
        outcome="completed",
        reason="reached",
    )
    assert status(store, "callback", callback["code"]) == "completed"
    campaign = seeder.seed("campaign")
    lst = seeder.seed("campaign_list", campaign=campaign["id"])
    records.transition_record(store, "campaign_list", lst["code"], "ready", ACTOR)
    act(store, "start_campaign", campaign=campaign["code"])
    assert status(store, "campaign", campaign["code"]) == "active"
    act(store, "pause_campaign", campaign=campaign["code"], reason="list")
    assert status(store, "campaign", campaign["code"]) == "paused"


def test_lead_attempt_walks_status(store, seeder):
    lead = seeder.seed("lead")
    agent = seeder.seed("agent")
    act(
        store,
        "record_lead_attempt",
        lead=lead["code"],
        agent=agent["code"],
        attempted_at="2026-01-15 10:00",
        outcome="no_answer",
    )
    updated = records.get_record(store, "lead", lead["code"])
    assert updated["attempts"] == lead["attempts"] + 1


def test_invoice_issue_credit_pay(store, seeder):
    invoice = seeder.seed("client_invoice")
    seeder.seed("invoice_line", invoice=invoice["id"], quantity=1, unit_price=10000, amount=10000)
    act(store, "issue_invoice", invoice=invoice["code"])
    assert status(store, "client_invoice", invoice["code"]) == "issued"
    note = seeder.seed("credit_note", invoice=invoice["id"], amount=2000)
    records.transition_record(store, "credit_note", note["code"], "issued", ACTOR)
    act(store, "apply_credit_note", credit_note=note["code"])
    with pytest.raises(CalllineError):
        act(store, "pay_invoice", invoice=invoice["code"], amount=12000)
    act(store, "pay_invoice", invoice=invoice["code"], amount=10000)
    assert status(store, "client_invoice", invoice["code"]) == "paid"


def test_resolve_finding_and_assign_extension(store, seeder):
    finding = seeder.seed("audit_finding")
    records.transition_record(store, "audit_finding", finding["code"], "in_progress", ACTOR)
    act(store, "resolve_finding", finding=finding["code"], reason="fixed")
    assert status(store, "audit_finding", finding["code"]) == "resolved"
    site = seeder.seed("site")
    extension = seeder.seed("extension", site=site["id"])
    agent = seeder.seed("agent", site=site["id"])
    records.transition_record(store, "agent", agent["code"], "training", ACTOR)
    records.transition_record(store, "agent", agent["code"], "active", ACTOR)
    act(store, "assign_extension_site_check", extension=extension["code"], agent=agent["code"])
    updated = records.get_record(store, "extension", extension["code"])
    assert updated["agent"] == agent["id"]


def test_move_actions(store, seeder):
    client = seeder.seed("client")
    act(store, "activate_client", client=client["code"])
    assert status(store, "client", client["code"]) == "active"
    queue = seeder.seed("queue")
    act(store, "activate_queue", queue=queue["code"])
    assert status(store, "queue", queue["code"]) == "active"
    forecast = seeder.seed("forecast")
    act(store, "publish_forecast_supersede", forecast=forecast["code"])
    assert status(store, "forecast", forecast["code"]) == "published"
    budget = seeder.seed("budget")
    act(store, "approve_budget", budget=budget["code"])
    assert status(store, "budget", budget["code"]) == "approved"
    agent = seeder.seed("agent")
    records.transition_record(store, "agent", agent["code"], "training", ACTOR)
    act(store, "activate_agent", agent=agent["code"])
    assert status(store, "agent", agent["code"]) == "active"
    contract = seeder.seed("contract")
    act(store, "activate_contract", contract=contract["code"])
    assert status(store, "contract", contract["code"]) == "active"


def test_guard_table_and_result_shape(store, seeder):
    from callline.actions_engine import ActionContext

    ctx = ActionContext(store, ACTOR, {})
    ctx.guards((True, "never", "unused"), (1 == 1, "never", "unused"))
    with pytest.raises(CalllineError) as caught:
        ctx.guards((True, "never", "unused"), (False, "guard_code", "guard message"))
    assert caught.value.code == "guard_code"
    queue = seeder.seed("queue")
    assert ctx.result_of(queue, "queue", "status", extra=3) == {
        "queue": queue["code"],
        "status": queue["status"],
        "extra": 3,
    }
    refusals(
        store,
        "activate_queue",
        ("unknown_param", {"queue": queue["code"], "bogus": 1}),
        ("missing_param", {}),
    )
