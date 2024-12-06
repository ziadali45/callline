"""Seeded exact-figure scenarios for scheduling and interactions.

Reports use hand-computed figures, actions exact result payloads, and
refusals their stable error codes. Names are unique per scenario because
several reports group by name. ``ts("04-06 08")`` is 2026-04-06T08:00 UTC.
"""

import pytest

from callline import records
from callline.actions import run_action
from callline.reports_engine import run_report
from harness import ACTOR, error_payload, refuse_action, refused, run_json, status_of


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def move(store, entity, code, target):
    return records.transition_record(store, entity, code, target, ACTOR)


def report(store, name, **params):
    result = run_report(store, name, params)
    assert result["report"] == name
    return result


def pairs(result, *keys):
    return [tuple(row[key] for key in keys) for row in result["rows"]]


def ts(short):
    clock = short[6:] + (":00:00" if len(short) == 8 else ":00" if len(short) == 11 else "")
    return f"2026-{short[:5]}T{clock}+00:00"


def agent(seeder, name):
    slug = name.lower().replace(" ", ".")
    return seeder.seed("agent", name=name, email=f"{slug}@ops.test", employee_no=f"E-{slug}")


def queue(seeder, name):
    return seeder.seed("queue", name=name)


def shift(seeder, who, where, start, end, breaks=30):
    fields = dict(agent=who["id"], queue=where["id"], starts_at=ts(start), ends_at=ts(end))
    return seeder.seed("shift", planned_break_minutes=breaks, **fields)


def leave(seeder, who, kind, starts, ends, days):
    fields = dict(agent=who["id"], kind=kind, starts_on=starts, ends_on=ends, days=days)
    return seeder.seed("leave_request", **fields)


def overtime(seeder, who, hours, work_date="2026-03-02"):
    return seeder.seed("overtime_request", agent=who["id"], hours=hours, work_date=work_date)


def ticket(seeder, where, priority="normal", who=None, subject="printer jam"):
    extra = {"agent": who["id"]} if who else {}
    return seeder.seed("ticket", queue=where["id"], priority=priority, subject=subject, **extra)


def call(seeder, where, talk=180, wait=20, wrap=30):
    fields = dict(queue=where["id"], talk_seconds=talk, wait_seconds=wait, wrapup_seconds=wrap)
    return seeder.seed("call", **fields)


def callback(seeder, where, phone, due, attempts):
    fields = dict(queue=where["id"], phone_number=phone, due_at=ts(due), attempts=attempts)
    return seeder.seed("callback", **fields)


def upd(store, entity, code, **values):
    return records.update_record(store, entity, code, values, ACTOR)


def complete_call(store, record):
    for target in ("ringing", "answered", "completed"):
        move(store, "call", record["code"], target)


# --- Scheduling reports
def test_shift_absence_swap_and_missed_reports(store, seeder):
    where = queue(seeder, "Status Q")
    ada, ben = agent(seeder, "Ada St"), agent(seeder, "Ben St")
    shift(seeder, ada, where, "04-06 08", "04-06 12")
    shift(seeder, ada, where, "04-06 13", "04-06 17")
    live = shift(seeder, ben, where, "04-06 08", "04-06 16")
    move(store, "shift", live["code"], "in_progress")
    done = shift(seeder, ben, where, "04-07 08", "04-07 16")
    move(store, "shift", done["code"], "in_progress")
    move(store, "shift", done["code"], "completed")
    for day in ("08", "15", "16"):
        gone = shift(seeder, ada, where, f"04-{day} 08", f"04-{day} 16")
        move(store, "shift", gone["code"], "missed")
    one = shift(seeder, ben, where, "04-15 08", "04-15 16")
    move(store, "shift", one["code"], "missed")
    off = shift(seeder, ben, where, "04-09 08", "04-09 16")
    move(store, "shift", off["code"], "cancelled")
    first = shift(seeder, ada, where, "04-13 08", "04-13 16")
    swap = seeder.seed("shift_swap", shift=first["id"], requester=ada["id"], cover=ben["id"])
    act(store, "approve_swap", swap=swap["code"])
    second = shift(seeder, ada, where, "04-14 08", "04-14 16")
    seeder.seed("shift_swap", shift=second["id"], requester=ada["id"], cover=ben["id"])
    by_status = report(store, "shifts_by_status")
    expected = [("cancelled", 1), ("completed", 1), ("in_progress", 1)]
    assert pairs(by_status, "status", "shifts") == [*expected, ("missed", 4), ("scheduled", 4)]
    outcomes = report(store, "swap_outcomes")
    assert pairs(outcomes, "status", "swaps") == [("completed", 1), ("requested", 1)]
    missed = report(store, "missed_shift_rate_by_agent")
    assert pairs(missed, "agent", "missed") == [("Ben St", 1), ("Ada St", 3)]
    assert missed["alerts"] == 2
    kinds = ["sick", "sick", "sick", "emergency", "emergency", "unauthorised"]
    for index, kind in enumerate(kinds):
        seeder.seed("absence", agent=ada["id"], kind=kind, absence_date=f"2026-04-0{index + 1}")
    absence = report(store, "absence_by_kind")
    expected = [("sick", 3), ("emergency", 2), ("unauthorised", 1)]
    assert pairs(absence, "kind", "absences") == expected


def test_leave_overtime_holiday_and_shift_hour_reports(store, seeder):
    ada, ben, cy = (agent(seeder, n) for n in ("Ada Lv", "Ben Lv", "Cy Lv"))
    north = seeder.seed("team", name="North Lv", max_size=10)
    south = seeder.seed("team", name="South Lv", max_size=10)
    for who, team in [(ada, north), (ben, north), (cy, south)]:
        seeder.seed("team_member", team=team["id"], agent=who["id"])
    approved = [
        (ada, "annual", "2026-05-01", "2026-05-12", 12),
        (ada, "annual", "2026-06-01", "2026-06-11", 11),
        (ben, "sick", "2026-05-04", "2026-05-08", 5),
    ]
    for who, kind, starts, ends, days in approved:
        act(store, "approve_leave", leave=leave(seeder, who, kind, starts, ends, days)["code"])
    leave(seeder, ben, "annual", "2026-07-01", "2026-07-10", 10)  # requested: excluded
    rejected = leave(seeder, ada, "parental", "2026-08-01", "2026-08-20", 20)
    act(store, "reject_leave", leave=rejected["code"], reason="peak season")
    by_kind = report(store, "leave_by_kind")
    assert pairs(by_kind, "kind", "requests", "days") == [("annual", 2, 23), ("sick", 1, 5)]
    by_agent = report(store, "leave_days_by_agent")
    assert pairs(by_agent, "agent", "days") == [("Ada Lv", 23), ("Ben Lv", 5)]
    assert by_agent["alerts"] == 1  # only Ada exceeds 20 days
    for hours, day in [(16, "2026-03-02"), (16, "2026-03-03"), (9, "2026-03-04")]:
        act(store, "approve_overtime", request=overtime(seeder, ada, hours, day)["code"])
    overtime(seeder, ada, 16, "2026-03-05")  # requested: excluded everywhere
    act(store, "approve_overtime", request=overtime(seeder, cy, 11)["code"])
    worked = overtime(seeder, ben, 7)
    act(store, "approve_overtime", request=worked["code"])
    move(store, "overtime_request", worked["code"], "rejected")
    move(store, "overtime_request", worked["code"], "worked")
    denied = overtime(seeder, ben, 6, "2026-03-03")
    move(store, "overtime_request", denied["code"], "rejected")
    by_agent = report(store, "overtime_concentration_by_agent")
    assert pairs(by_agent, "agent", "hours") == [("Ada Lv", 41), ("Cy Lv", 11), ("Ben Lv", 7)]
    by_team = report(store, "overtime_concentration_by_team")
    assert pairs(by_team, "team", "hours") == [("North Lv", 48), ("South Lv", 11)]
    holidays = [("Early", "2026-12-24", True), ("Boundary", "2026-12-25", True)]
    holidays += [("Boxing", "2026-12-26", False), ("New Year", "2027-01-01", True)]
    for name, day, paid in holidays:
        seeder.seed("holiday", name=name, holiday_date=day, paid=paid)
    result = report(store, "holidays_upcoming", from_date="2026-12-25")
    expected = [("Boundary", "2026-12-25", 1), ("Boxing", "2026-12-26", 0)]
    expected += [("New Year", "2027-01-01", 1)]
    assert pairs(result, "name", "holiday_date", "paid") == expected
    sales, support = queue(seeder, "Sales Sh"), queue(seeder, "Support Sh")
    ada, ben, cy = (agent(seeder, n) for n in ("Ada Hr", "Ben Hr", "Cy Hr"))
    shift(seeder, ada, sales, "04-20 08", "04-20 12", 20)
    live = shift(seeder, ben, sales, "04-20 12", "04-20 16", 25)
    move(store, "shift", live["code"], "in_progress")
    done = shift(seeder, cy, support, "04-20 08", "04-20 16", 45)
    move(store, "shift", done["code"], "in_progress")
    move(store, "shift", done["code"], "completed")
    gone = shift(seeder, ben, sales, "04-21 08", "04-21 16", 99)
    move(store, "shift", gone["code"], "missed")
    off = shift(seeder, ada, support, "04-21 08", "04-21 16", 88)
    move(store, "shift", off["code"], "cancelled")
    hours = report(store, "shift_hours_by_queue")
    expected = [("Sales Sh", 2, 45), ("Support Sh", 1, 45)]
    assert pairs(hours, "queue", "shifts", "break_minutes") == expected


# --- Interactions reports
def test_call_reports_exact(store, seeder):
    sales, support = queue(seeder, "Sales Ca"), queue(seeder, "Support Ca")
    complete_call(store, call(seeder, sales, talk=200, wait=10, wrap=40))  # handle 240
    complete_call(store, call(seeder, sales, talk=100, wait=30, wrap=20))  # handle 120
    call(seeder, sales, talk=999, wait=999, wrap=999)  # queued
    dropped = call(seeder, sales, talk=0, wait=95, wrap=0)
    move(store, "call", dropped["code"], "abandoned")
    complete_call(store, call(seeder, support, talk=300, wait=15, wrap=60))  # handle 360
    by_queue = report(store, "calls_by_queue")
    expected = [("Sales Ca", "abandoned", 1), ("Sales Ca", "completed", 2)]
    expected += [("Sales Ca", "queued", 1), ("Support Ca", "completed", 1)]
    assert pairs(by_queue, "queue", "status", "calls") == expected
    abandon = report(store, "abandon_rate")
    expected = [("Sales Ca", 4, 1), ("Support Ca", 1, 0)]
    assert pairs(abandon, "queue", "offered", "abandoned") == expected
    assert abandon["alerts"] == 1  # any abandonment alerts
    spread = report(store, "handle_time_distribution_by_queue")
    expected = [("Sales Ca", 2, 18000, 2000), ("Support Ca", 1, 36000, 1500)]
    assert pairs(spread, "queue", "calls", "avg_handle_x100", "avg_wait_x100") == expected


def test_ticket_callback_survey_and_escalation_reports(store, seeder):
    where = queue(seeder, "Priority Q")
    ada, ben = agent(seeder, "Ada Tk"), agent(seeder, "Ben Tk")
    for index in range(21):
        ticket(seeder, where, "normal", who=ada, subject=f"ada ticket {index}")
    for index in range(2):
        ticket(seeder, where, "high", who=ben, subject=f"ben ticket {index}")
    for index in range(26):
        ticket(seeder, where, "urgent", subject=f"urgent ticket {index}")
    ticket(seeder, where, "low", subject="one low ticket")
    closed = ticket(seeder, where, "urgent", who=ada, subject="already closed")
    act(store, "close_ticket", ticket=closed["code"], reason="done")
    resolved = ticket(seeder, where, "high", subject="already resolved")
    for target in ("assigned", "in_progress", "waiting", "resolved"):
        move(store, "ticket", resolved["code"], target)
    by_priority = report(store, "ticket_overdue_by_priority", as_of="2026-01-15T00:00:00+00:00")
    expected = [("high", 2, 0), ("low", 1, 0), ("normal", 21, 0), ("urgent", 26, 0)]
    assert pairs(by_priority, "priority", "open_tickets", "overdue") == expected
    assert by_priority["alerts"] == 0
    by_agent = report(store, "tickets_by_agent")
    assert pairs(by_agent, "agent", "tickets") == [("Ada Tk", 21), ("Ben Tk", 2)]
    assert by_agent["alerts"] == 1  # 21 > 20
    where = queue(seeder, "Callback Q")
    ada, ben = agent(seeder, "Ada Sv"), agent(seeder, "Ben Sv")
    early = callback(seeder, where, "+441111", "04-20 09", 4)
    boundary = callback(seeder, where, "+442222", "04-20 12", 1)
    move(store, "callback", boundary["code"], "due")
    callback(seeder, where, "+443333", "04-20 12:00:01", 0)  # after until
    done = callback(seeder, where, "+444444", "04-20 08", 2)
    act(
        store,
        "complete_callback_with_outcome",
        callback=done["code"],
        outcome="completed",
        reason="reached",
    )  # completed: excluded
    due = report(store, "callbacks_due", until=ts("04-20 12"))
    expected = [(early["code"], "Callback Q", "+441111", 4)]
    expected += [(boundary["code"], "Callback Q", "+442222", 1)]
    assert pairs(due, "code", "queue", "phone_number", "attempts") == expected
    assert pairs(due, "due_at") == [(ts("04-20 09"),), (ts("04-20 12"),)]
    assert due["alerts"] == 1  # 4 attempts exceeds 3
    for who, score in [(ada, 5), (ada, 4), (ada, 4), (ben, 2)]:
        seeder.seed("survey_response", agent=who["id"], score=score)
    scores = report(store, "survey_promoter_detractor_by_agent")
    expected = [("Ada Sv", 3, 433), ("Ben Sv", 1, 200)]
    assert pairs(scores, "agent", "responses", "avg_score_x100") == expected
    raised = ticket(seeder, where, "urgent", subject="escalate me")
    for level in (1, 2, 2, 3):
        seeder.seed("escalation", ticket=raised["id"], raised_by=ada["id"], level=level)
    settled = seeder.seed("escalation", ticket=raised["id"], raised_by=ben["id"], level=3)
    move(store, "escalation", settled["code"], "acknowledged")
    move(store, "escalation", settled["code"], "resolved")  # excluded
    open_rows = report(store, "escalation_ageing_bands", as_of="2026-01-15T12:00:00+00:00")
    assert pairs(open_rows, "level", "open_escalations") == [(1, 1), (2, 2), (3, 1)]
    assert open_rows["alerts"] == 0


# --- Actions
def test_leave_overtime_absence_and_swap_actions(store, seeder):
    ada = agent(seeder, "Ada Act")
    approved = leave(seeder, ada, "annual", "2026-09-01", "2026-09-07", 7)
    result = act(store, "approve_leave", leave=approved["code"])
    assert result == {"leave": approved["code"], "days": 7}
    assert status_of(store, "leave_request", approved["code"]) == "approved"
    refuse_action(
        store,
        "bad_transition",
        "approve_leave",
        leave=approved["code"],
    )
    rejected = leave(seeder, ada, "unpaid", "2026-10-01", "2026-10-03", 3)
    result = act(store, "reject_leave", leave=rejected["code"], reason="no cover")
    assert result == {"leave": rejected["code"]}
    record = records.get_record(store, "leave_request", rejected["code"])
    assert record["status"] == "rejected" and "requested->rejected: no cover" in record["notes"]
    refuse_action(
        store,
        "missing_param",
        "reject_leave",
        leave=rejected["code"],
    )
    request = overtime(seeder, ada, 6)
    result = act(store, "approve_overtime", request=request["code"])
    assert result == {"request": request["code"], "hours": 6}
    denied = overtime(seeder, ada, 4, "2026-03-10")
    move(store, "overtime_request", denied["code"], "rejected")
    refuse_action(
        store,
        "bad_transition",
        "approve_overtime",
        request=denied["code"],
    )
    assert status_of(store, "overtime_request", denied["code"]) == "rejected"
    params = dict(agent=ada["code"], absence_date="2026-04-29", kind="emergency")
    result = act(store, "record_absence", **params)
    assert result["kind"] == "emergency" and result["absence"].startswith("ABS-")
    record = records.get_record(store, "absence", result["absence"])
    assert (record["status"], record["agent"], record["absence_date"]) == (
        "verified",
        ada["id"],
        "2026-04-29",
    )
    refuse_action(
        store,
        "bad_choice",
        "record_absence",
        **{**params, "kind": "holiday"},
    )
    refuse_action(
        store,
        "not_found",
        "record_absence",
        **{**params, "agent": "AGT-9999"},
    )

    where = queue(seeder, "Swap Act Q")
    ada, ben, cy = (agent(seeder, n) for n in ("Ada Sa", "Ben Sa", "Cy Sa"))
    original = shift(seeder, ada, where, "04-27 08", "04-27 16")
    swap = seeder.seed("shift_swap", shift=original["id"], requester=ada["id"], cover=ben["id"])
    result = act(store, "approve_swap", swap=swap["code"])
    assert result == {"swap": swap["code"], "shift": original["code"], "cover": ben["id"]}
    assert records.get_record(store, "shift", original["code"])["agent"] == ben["id"]
    assert status_of(store, "shift_swap", swap["code"]) == "completed"
    refuse_action(
        store,
        "swap_stale",
        "approve_swap",
        swap=swap["code"],
    )
    # A swap whose shift was reassigned to a third agent first is stale too,
    # and the refusal leaves both records untouched.
    second = shift(seeder, ada, where, "04-28 08", "04-28 16")
    stale = seeder.seed("shift_swap", shift=second["id"], requester=ada["id"], cover=ben["id"])
    upd(store, "shift", second["code"], agent=cy["id"])
    refuse_action(
        store,
        "swap_stale",
        "approve_swap",
        swap=stale["code"],
    )
    assert status_of(store, "shift_swap", stale["code"]) == "requested"
    assert records.get_record(store, "shift", second["code"])["agent"] == cy["id"]


@pytest.mark.parametrize("start,attempts", [("sched", 0), ("sched", 4), ("due", 2), ("due", 5)])
def test_complete_callback_attempts_and_cap(store, seeder, start, attempts):
    where = queue(seeder, f"Cb {start} {attempts}")
    record = callback(seeder, where, "+449999", "04-20 09", attempts)
    if start == "due":
        move(store, "callback", record["code"], "due")
    if attempts == 5:  # completing would need a sixth attempt: refused, rolled back
        refuse_action(
            store,
            "callback_attempts_exhausted",
            "complete_callback_with_outcome",
            callback=record["code"],
            outcome="completed",
            reason="reached",
        )
        kept = records.get_record(store, "callback", record["code"])
        assert (kept["status"], kept["attempts"]) == ("due", 5)
        return
    result = act(
        store,
        "complete_callback_with_outcome",
        callback=record["code"],
        outcome="completed",
        reason="reached",
    )
    assert result == {
        "callback": record["code"],
        "status": "completed",
        "attempts": attempts + 1,
        "outcome": "completed",
    }
    assert status_of(store, "callback", record["code"]) == "completed"


def test_assign_and_escalate_ticket_actions(store, seeder):
    where = queue(seeder, "Ticket Act Q")
    ada, ben = agent(seeder, "Ada Ta"), agent(seeder, "Ben Ta")
    for who in (ada, ben):
        move(store, "agent", who["code"], "training")
        move(store, "agent", who["code"], "active")
    open_ticket = ticket(seeder, where, "high", subject="assign me")
    code = open_ticket["code"]
    result = act(store, "assign_ticket_to_agent", ticket=code, agent=ada["code"])
    assert result == {
        "ticket": code,
        "status": "assigned",
        "agent": ada["code"],
        "queue_skills_checked": 0,
    }
    # Reassignment while assigned keeps the status and swaps the agent.
    result = act(store, "assign_ticket_to_agent", ticket=code, agent=ben["code"])
    assert result == {
        "ticket": code,
        "status": "assigned",
        "agent": ben["code"],
        "queue_skills_checked": 0,
    }
    assert records.get_record(store, "ticket", code)["agent"] == ben["id"]
    params = dict(
        ticket=code, raised_by=ada["code"], level=3, reason="sla", raised_at=ts("04-20 10")
    )
    result = act(store, "escalate_overdue_ticket", **params)
    assert result["level"] == 3
    escalation = records.get_record(store, "escalation", result["escalation"])
    assert (escalation["ticket"], escalation["raised_by"], escalation["status"]) == (
        open_ticket["id"],
        ada["id"],
        "raised",
    )
    assert status_of(store, "ticket", code) == "assigned"  # untouched
    for level in (0, 4):
        refuse_action(
            store,
            "out_of_range",
            "escalate_overdue_ticket",
            **{**params, "level": level},
        )


CLOSE_PATHS = "open assigned assigned,in_progress assigned,in_progress,waiting "
CLOSE_PATHS += "assigned,in_progress,waiting,resolved"


@pytest.mark.parametrize("path", CLOSE_PATHS.split())
def test_close_ticket_from_every_open_status_of(store, seeder, path):
    where = queue(seeder, f"Close {path}")
    open_ticket = ticket(seeder, where, "normal", subject="close me")
    for target in path.split(",") if path != "open" else []:
        move(store, "ticket", open_ticket["code"], target)
    result = act(store, "close_ticket", ticket=open_ticket["code"], reason="fixed")
    assert result == {"ticket": open_ticket["code"], "status": "closed"}
    refuse_action(
        store,
        "ticket_closed",
        "close_ticket",
        ticket=open_ticket["code"],
        reason="again",
    )


# --- Validator refusals and boundary successes
SHIFT_CASES = [("08", "08", "shift_window"), ("08", "07:59", "shift_window")]
SHIFT_CASES += [("07", "09", "shift_overlap"), ("15", "17", "shift_overlap")]
SHIFT_CASES += [("09", "10", "shift_overlap"), ("07", "17", "shift_overlap")]


@pytest.mark.parametrize("starts,ends,code", SHIFT_CASES)
def test_shift_window_and_overlap_refused(store, seeder, starts, ends, code):
    # Against a seeded 08:00-16:00 shift: zero/reversed windows, then overlaps
    # ending inside, starting inside, enclosed, and enclosing it.
    where = queue(seeder, f"Win {starts} {ends}")
    ada = agent(seeder, f"Ada Win {starts} {ends}")
    shift(seeder, ada, where, "05-05 08", "05-05 16")
    refused(code, shift, seeder, ada, where, f"05-05 {starts}", f"05-05 {ends}")


def test_shift_adjacency_and_leave_overtime_callback_caps(store, seeder):
    where = queue(seeder, "Adjacent Q")
    ada, ben = agent(seeder, "Ada Adj"), agent(seeder, "Ben Adj")
    shift(seeder, ada, where, "05-06 08", "05-06 12")
    touching = shift(seeder, ada, where, "05-06 12", "05-06 16")
    same_time = shift(seeder, ben, where, "05-06 08", "05-06 12")
    assert same_time["agent"] == ben["id"]
    cancelled = shift(seeder, ada, where, "05-07 08", "05-07 16")
    move(store, "shift", cancelled["code"], "cancelled")
    replacement = shift(seeder, ada, where, "05-07 08", "05-07 16")
    assert replacement["code"] != cancelled["code"]
    refused("shift_overlap", upd, store, "shift", touching["code"], starts_at=ts("05-06 11"))
    assert records.get_record(store, "shift", touching["code"])["starts_at"] == ts("05-06 12")

    ada = agent(seeder, "Ada Bal")
    exact = leave(seeder, ada, "annual", "2026-11-02", "2026-11-06", 5)  # days == span
    refused("leave_balance", leave, seeder, ada, "annual", "2026-12-01", "2026-12-05", 6)
    refused("date_order", leave, seeder, ada, "sick", "2026-12-10", "2026-12-01", 1)
    refused("leave_balance", upd, store, "leave_request", exact["code"], days=6)
    assert records.get_record(store, "leave_request", exact["code"])["days"] == 5
    assert overtime(seeder, ada, 16)["hours"] == 16  # cap boundary is allowed
    for hours, day in [(17, "2026-03-17"), (40, "2026-03-20")]:
        refused("overtime_cap", overtime, seeder, ada, hours, day)
    where = queue(seeder, "Attempts Q")
    assert callback(seeder, where, "+447777", "04-20 09", 5)["attempts"] == 5
    for attempts in (6, 9):
        refused(
            "callback_attempts", callback, seeder, where, "+447777", "04-20 09", attempts
        )


def test_call_timing_ticket_due_and_swap_parties(store, seeder):
    where = queue(seeder, "Timing Q")
    talked = call(seeder, where, talk=45)
    refused("call_timing", move, store, "call", talked["code"], "abandoned")
    assert status_of(store, "call", talked["code"]) == "queued"
    silent = call(seeder, where, talk=0, wrap=0)
    move(store, "call", silent["code"], "ringing")
    move(store, "call", silent["code"], "answered")
    refused("call_timing", move, store, "call", silent["code"], "completed")
    assert status_of(store, "call", silent["code"]) == "answered"
    dropped = call(seeder, where, talk=0, wrap=0)
    assert move(store, "call", dropped["code"], "abandoned")["status"] == "abandoned"
    done = call(seeder, where, talk=90)
    complete_call(store, done)
    refused("call_timing", upd, store, "call", done["code"], talk_seconds=0)
    assert records.get_record(store, "call", done["code"])["talk_seconds"] == 90

    where = queue(seeder, "Due Q")
    ada = agent(seeder, "Ada Due")
    opened = ts("04-20 09")
    fields = dict(queue=where["id"], subject="x", opened_at=opened, due_at=opened)
    same = seeder.seed("ticket", **fields)
    assert same["status"] == "open"  # due == opened is allowed
    refused("ticket_due", seeder.seed, "ticket", **{**fields, "due_at": ts("04-20 08:59:59")})
    refused("ticket_due", upd, store, "ticket", same["code"], due_at=ts("04-20 08"))
    original = shift(seeder, ada, where, "05-11 08", "05-11 16")
    refused(
        "swap_parties",
        seeder.seed,
        "shift_swap",
        shift=original["id"],
        requester=ada["id"],
        cover=ada["id"],
    )
    seeder.seed("holiday", name="F Day", holiday_date="2026-05-12", paid=True)
    fields = dict(name="F Day", holiday_date="2026-05-12", paid=False)
    refused("duplicate_value", seeder.seed, "holiday", **fields)
    other = seeder.seed("holiday", name="F Day", holiday_date="2027-05-12", paid=True)
    assert other["holiday_date"] == "2027-05-12"


# --- Lifecycle refusals ---------------------------------------------------
# Cases encode "entity:target" or "entity:step,step>target".

ILLEGAL_FIRST = (
    "shift:completed shift_swap:completed absence:closed leave_request:taken "
    "overtime_request:worked holiday:declared call:answered call:completed "
    "interaction:resolved callback:completed callback:failed ticket:in_progress "
    "ticket:resolved escalation:resolved survey_response:actioned "
    "shift:bogus_status:bad_status ticket:bogus_status:bad_status "
    "callback:bogus_status:bad_status leave_request:bogus_status:bad_status "
)
TERMINAL = (
    "shift:cancelled>in_progress absence:verified,closed>verified "
    "leave_request:approved,rejected,taken>approved "
    "overtime_request:approved,rejected,worked>approved holiday:observed>declared "
    "call:abandoned>ringing interaction:closed>open callback:cancelled>due "
    "ticket:closed>assigned escalation:acknowledged,resolved>acknowledged "
    "survey_response:reviewed,actioned>reviewed"
)


@pytest.mark.parametrize("case", ILLEGAL_FIRST.split())
def test_illegal_first_transition_refused(store, seeder, case):
    entity, target, *code = case.split(":")
    record = seeder.seed(entity)
    refused(code[0] if code else "bad_transition", move, store, entity, record["code"], target)
    assert status_of(store, entity, record["code"]) == record["status"]


@pytest.mark.parametrize("case", TERMINAL.split())
def test_terminal_status_refuses_everything(store, seeder, case):
    entity, rest = case.split(":")
    path, target = rest.split(">")
    overrides = {"talk_seconds": 0, "wrapup_seconds": 0} if entity == "call" else {}
    record = seeder.seed(entity, **overrides)
    for step in path.split(","):
        move(store, entity, record["code"], step)
    refused("bad_transition", move, store, entity, record["code"], target)
    assert status_of(store, entity, record["code"]) == path.split(",")[-1]


# --- CLI leaves via run_json ----------------------------------------------
# ``add`` takes "field=value" pairs and builds the entity add leaf argv.


cli = run_json


def add(db, cs, entity, fields):
    argv = [entity, "add"]
    for pair in fields.split():
        name, value = pair.split("=", 1)
        argv += [f"--{name.replace('_', '-')}", value]
    return cli(db, cs, *argv)


def cli_setup(db, cs, client_name, queue_name, agent_name, slug):
    fields = f"name={client_name} industry=retail country=GB credit_limit=500.00"
    code, client, _ = add(db, cs, "client", fields)
    assert code == 0
    fields = f"name={queue_name} client={client['code']} channel=voice priority=3 "
    code, where, _ = add(db, cs, "queue", fields + "target_answer_seconds=20")
    assert code == 0
    fields = f"name={agent_name} email={slug}@cli.test employee_no=C-{slug} "
    fields += "hired_on=2026-01-05 languages=en employment=full_time"
    code, ada, _ = add(db, cs, "agent", fields)
    assert code == 0
    cli(db, cs, "agent", "transition", ada["code"], "training")
    cli(db, cs, "agent", "transition", ada["code"], "active")
    return where["code"], ada["code"]


def test_cli_shift_leave_reports_and_refusals(db_path, capsys):
    db, cs = db_path, capsys
    cli(db, cs, "init")
    where, ada = cli_setup(db, cs, "CLI-Client", "CLI-Queue", "Ada-CLI", "ada.cli")
    fields = f"agent={ada} queue={where} starts_at={ts('05-19 08')} ends_at={ts('05-19 16')} "
    code, shift_row, _ = add(db, cs, "shift", fields + "planned_break_minutes=30")
    assert code == 0 and shift_row["status"] == "scheduled"
    code, payload, _ = cli(db, cs, "report", "shifts_by_status")
    assert (code, payload["rows"]) == (0, [{"status": "scheduled", "shifts": 1}])
    fields = f"agent={ada} kind=annual starts_on=2026-06-01 ends_on=2026-06-05 days=5"
    code, leave_row, _ = add(db, cs, "leave_request", fields)
    assert code == 0
    code, payload, _ = cli(db, cs, "action", "approve_leave", "--leave", leave_row["code"])
    assert code == 0
    assert payload["result"] == {"leave": leave_row["code"], "days": 5}
    code, payload, _ = cli(db, cs, "report", "leave_days_by_agent")
    assert payload["rows"] == [{"agent": "Ada-CLI", "days": 5}]
    fields = f"agent={ada} work_date=2026-05-19 hours=17 rate_multiplier_pct=50 reason=peak"
    code, _payload, err = add(db, cs, "overtime_request", fields)
    assert code == 1 and error_payload(err)["error"] == "overtime_cap"  # conflicts exit 1
    code, _payload, err = cli(db, cs, "leave_request", "transition", leave_row["code"], "taken")
    assert code == 1 and error_payload(err)["error"] == "bad_transition"
    code, payload, _ = cli(db, cs, "leave_request", "show", leave_row["code"])
    assert code == 0 and payload["status"] == "approved"


def test_cli_ticket_callback_and_param_reports(db_path, capsys):
    db, cs = db_path, capsys
    cli(db, cs, "init")
    where, ada = cli_setup(db, cs, "CLI-Client-Two", "CLI-Queue-Two", "Ben-CLI", "ben.cli")
    fields = f"queue={where} subject=x priority=urgent opened_at={ts('05-19 09')} "
    code, ticket_row, _ = add(db, cs, "ticket", fields + f"due_at={ts('05-20 09')} customer_ref=c1")
    assert code == 0
    tcode = ticket_row["code"]
    code, payload, _ = cli(
        db, cs, "action", "assign_ticket_to_agent", "--ticket", tcode, "--agent", ada
    )
    assert payload["result"]["status"] == "assigned"
    code, payload, _ = cli(
        db, cs, "report", "ticket_overdue_by_priority", "--as-of", ts("05-19 00")
    )
    assert payload["rows"] == [
        {"priority": "urgent", "open_tickets": 1, "overdue": 0, "overdue_bp": 0}
    ]
    fields = f"queue={where} phone_number=+446666 due_at={ts('05-19 10')} attempts=4 "
    code, callback_row, _ = add(db, cs, "callback", fields + "reason=follow-up")
    assert code == 0
    # attempts=4 trips the callbacks_due alert, so the leaf exits 1.
    code, payload, _ = cli(db, cs, "report", "callbacks_due", "--until", ts("05-19 12"))
    assert code == 1 and payload["alerts"] == 1
    assert payload["rows"][0]["code"] == callback_row["code"]
    code, payload, _ = cli(
        db,
        cs,
        "action",
        "complete_callback_with_outcome",
        "--callback",
        callback_row["code"],
        "--outcome",
        "completed",
        "--reason",
        "reached",
    )
    assert payload["result"]["attempts"] == 5
    code, payload, _ = cli(db, cs, "report", "holidays_upcoming", "--from-date", "2027-01-01")
    assert (code, payload["rows"]) == (0, [])
