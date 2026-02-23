"""Finance review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_finance(store, seeder):
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    sheet = seeder.seed(
        "timesheet",
        agent=ann["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=160,
        overtime_hours=10,
    )
    heavy = seeder.seed(
        "timesheet",
        agent=bob["id"],
        period_start="2026-01-01",
        period_end="2026-01-31",
        regular_hours=190,
        overtime_hours=30,
    )
    for entry in (sheet, heavy):
        move_record(store, "timesheet", entry, "submitted")
    award = seeder.seed(
        "bonus_award",
        agent=ann["id"],
        reason="quality",
        amount=25000,
        awarded_on="2026-01-15",
    )
    move_record(store, "bonus_award", award, "approved")
    return ann, sheet, heavy, award


def test_approve_timesheet_review_guard(store, seeder):
    _ann, sheet, heavy, _award = seed_finance(store, seeder)
    refuse_action(
        store,
        "timesheet_hours_above_cap",
        "approve_timesheet_review_guard",
        timesheet=heavy["code"],
        max_hours=180,
        reason="hours verified by lead",
    )
    result = act(
        store,
        "approve_timesheet_review_guard",
        timesheet=sheet["code"],
        max_hours=180,
        reason="hours verified by lead",
    )
    exact(result, timesheet=sheet["code"], status="approved", total_hours=170)
    assert status_of(store, "timesheet", sheet["code"]) == "approved"


def test_pay_bonus_review_guard(store, seeder):
    ann, _sheet, _heavy, award = seed_finance(store, seeder)
    refuse_action(
        store,
        "bonus_pay_reason_short",
        "pay_bonus_review_guard",
        bonus_award=award["code"],
        reason="pay",
    )
    result = act(
        store,
        "pay_bonus_review_guard",
        bonus_award=award["code"],
        reason="payroll run confirmed",
    )
    exact(result, bonus_award=award["code"], status="paid", amount=25000)
    move_record(store, "agent", ann, "on_leave")
    second = seeder.seed(
        "bonus_award",
        agent=ann["id"],
        reason="sales",
        amount=15000,
        awarded_on="2026-01-16",
    )
    move_record(store, "bonus_award", second, "approved")
    refuse_action(
        store,
        "bonus_agent_inactive",
        "pay_bonus_review_guard",
        bonus_award=second["code"],
        reason="payroll run confirmed",
    )
