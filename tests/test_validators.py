import pytest

from callline import records
from callline.errors import CalllineError
from harness import ACTOR


def refused(code, fn, *args, **kwargs):
    with pytest.raises(CalllineError) as caught:
        fn(*args, **kwargs)
    assert caught.value.code == code


def test_invoice_math_refused(store, seeder):
    contract = seeder.seed("contract")
    refused(
        "invoice_math",
        records.create_record,
        store,
        "client_invoice",
        {
            "contract": contract["id"],
            "period_start": "2026-01-01",
            "period_end": "2026-01-31",
            "subtotal": 100,
            "tax": 20,
            "total": 999,
            "due_on": "2026-02-15",
        },
        ACTOR,
    )


def test_date_order_refused(store, seeder):
    client = seeder.seed("client")
    refused(
        "date_order",
        records.create_record,
        store,
        "contract",
        {
            "client": client["id"],
            "name": "bad",
            "starts_on": "2026-12-31",
            "ends_on": "2026-01-01",
            "monthly_fee": 100,
            "seat_commitment": 1,
            "service_hours": 10,
        },
        ACTOR,
    )


def test_credit_cap_refused(store, seeder):
    invoice = seeder.seed("client_invoice")
    note = seeder.seed("credit_note", invoice=invoice["id"], amount=11000)
    records.transition_record(store, "credit_note", note["code"], "issued", ACTOR)
    second = seeder.seed("credit_note", invoice=invoice["id"], amount=2000)
    refused(
        "credit_cap",
        records.transition_record,
        store,
        "credit_note",
        second["code"],
        "issued",
        ACTOR,
    )


def test_team_capacity_refused(store, seeder):
    team = seeder.seed("team", max_size=1)
    seeder.seed("team_member", team=team["id"])
    refused("team_capacity", seeder.seed, "team_member", team=team["id"])


def test_roster_overlap_refused(store, seeder):
    entry = seeder.seed("roster_entry")
    refused(
        "roster_overlap",
        seeder.seed,
        "roster_entry",
        agent=entry["agent"],
        work_date=entry["work_date"],
    )


def test_shift_overlap_refused(store, seeder):
    shift = seeder.seed("shift")
    refused("shift_overlap", seeder.seed, "shift", agent=shift["agent"])


def test_swap_same_agent_refused(store, seeder):
    shift = seeder.seed("shift")
    refused(
        "swap_parties",
        seeder.seed,
        "shift_swap",
        shift=shift["id"],
        requester=shift["agent"],
        cover=shift["agent"],
    )


def test_leave_days_exceed_span(store, seeder):
    refused("leave_balance", seeder.seed, "leave_request", days=99)


def test_overtime_cap(store, seeder):
    refused("overtime_cap", seeder.seed, "overtime_request", hours=20)


def test_call_timing_abandoned_with_talk(store, seeder):
    call = seeder.seed("call")
    records.transition_record(store, "call", call["code"], "ringing", ACTOR)
    refused(
        "call_timing", records.transition_record, store, "call", call["code"], "abandoned", ACTOR
    )


def test_qa_self_evaluation_refused(store, seeder):
    agent = seeder.seed("agent")
    refused("qa_parties", seeder.seed, "qa_evaluation", agent=agent["id"], evaluator=agent["id"])


def test_course_capacity_refused(store, seeder):
    course = seeder.seed("training_course", capacity=1)
    seeder.seed("training_enrollment", course=course["id"])
    refused("course_capacity", seeder.seed, "training_enrollment", course=course["id"])


def test_lead_attempts_cap(store, seeder):
    refused("lead_attempts", seeder.seed, "lead", attempts=7)


def test_extension_both_owners_refused(store, seeder):
    agent = seeder.seed("agent")
    queue = seeder.seed("queue")
    refused("extension_owner", seeder.seed, "extension", agent=agent["id"], queue=queue["id"])


def test_staffing_gap_refused_on_approve(store, seeder):
    plan = seeder.seed("staffing_plan", required_agents=10, planned_agents=10, shrinkage_pct=50)
    refused(
        "staffing_gap",
        records.transition_record,
        store,
        "staffing_plan",
        plan["code"],
        "approved",
        ACTOR,
    )


def test_snapshot_math_refused(store, seeder):
    refused("snapshot_math", seeder.seed, "service_snapshot", offered=10, answered=9, abandoned=5)


def test_break_limit_refused(store, seeder):
    aux = seeder.seed("aux_code", max_minutes=15)
    refused("break_limit", seeder.seed, "break_entry", aux_code=aux["id"], minutes=30)


def test_duplicate_unique_refused(store, seeder):
    skill = seeder.seed("skill")
    refused("duplicate_value", seeder.seed, "skill", name=skill["name"])


def test_bad_reference_refused(store, seeder):
    refused("bad_reference", seeder.seed, "queue", client=99999)


def test_bad_choice_refused(store, seeder):
    refused("bad_choice", seeder.seed, "queue", channel="carrier_pigeon")


def test_out_of_range_refused(store, seeder):
    refused("out_of_range", seeder.seed, "queue", priority=99)
