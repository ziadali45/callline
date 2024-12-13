"""Exact-figure scenarios for scheduling insight reports and actions."""

import callline.actions_scheduling_insight
import callline.reports_scheduling_insight  # noqa: F401  (registers both)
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
    "shift_break_load_by_queue",
    "swap_cover_demand_by_agent",
    "absence_weekday_mix",
    "leave_kind_load",
    "overtime_rate_mix",
    "holiday_site_load",
    "agent_schedule_depth",
    "queue_shift_mix",
]
ACTION_NAMES = [
    "cancel_shift_guard",
    "reject_swap_guard",
    "close_absence_guard",
    "mark_holiday_observed_guard",
]


def scenario(store, seeder):
    maya = named_agent(seeder, "Maya")
    ben = named_agent(seeder, "Ben")
    queue = seeder.seed("queue", name="Sched Q")
    shift = seeder.seed(
        "shift",
        agent=maya["id"],
        queue=queue["id"],
        starts_at="2026-04-06T08:00:00+00:00",
        ends_at="2026-04-06T16:00:00+00:00",
        planned_break_minutes=30,
    )
    done = seeder.seed(
        "shift",
        agent=maya["id"],
        queue=queue["id"],
        starts_at="2026-04-07T08:00:00+00:00",
        ends_at="2026-04-07T16:00:00+00:00",
        planned_break_minutes=45,
    )
    walk_record(store, "shift", done, "in_progress", "completed")
    swap = seeder.seed("shift_swap", shift=shift["id"], requester=maya["id"], cover=ben["id"])
    absence = seeder.seed("absence", agent=maya["id"], kind="sick", absence_date="2026-04-06")
    walk_record(store, "absence", absence, "verified")
    leave = seeder.seed(
        "leave_request",
        agent=maya["id"],
        kind="annual",
        starts_on="2026-05-01",
        ends_on="2026-05-05",
        days=5,
    )
    walk_record(store, "leave_request", leave, "approved")
    overtime = seeder.seed(
        "overtime_request",
        agent=maya["id"],
        work_date="2026-04-08",
        hours=4,
        rate_multiplier_pct=50,
        reason="peak",
    )
    walk_record(store, "overtime_request", overtime, "approved")
    holiday = seeder.seed("holiday", name="Spring Day", holiday_date="2026-04-10", paid=True)
    return shift, swap, absence, holiday


def test_registered_and_empty(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "scheduling")
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    scenario(store, seeder)
    assert row_tuples(
        report_result(store, "shift_break_load_by_queue"),
        "queue shifts completed missed break_minutes avg_break_x100 max_break agents",
    ) == [("Sched Q", 2, 1, 0, 75, 3750, 45, 1)]
    assert row_tuples(
        report_result(store, "swap_cover_demand_by_agent"),
        "agent swaps requested completed rejected requesters",
    ) == [("Ben", 1, 1, 0, 0, 1)]
    assert row_tuples(
        report_result(store, "absence_weekday_mix"),
        "weekday absences sick unauthorised verified agents",
    ) == [(1, 1, 1, 0, 1, 1)]
    assert row_tuples(
        report_result(store, "leave_kind_load"),
        "kind requests days avg_days_x100 approved taken agents",
    ) == [("annual", 1, 5, 500, 1, 0, 1)]
    assert row_tuples(
        report_result(store, "overtime_rate_mix"),
        "rate_multiplier_pct requests hours approved worked agents",
    ) == [(50, 1, 4, 1, 0, 1)]
    assert row_tuples(
        report_result(store, "holiday_site_load"),
        "site holidays paid observed first_holiday last_holiday",
    ) == [("all sites", 1, 1, 0, "2026-04-10", "2026-04-10")]
    assert row_tuples(
        report_result(store, "agent_schedule_depth"),
        "agent shifts absences leave_days overtime_hours",
    ) == [("Maya", 2, 1, 5, 4)]
    assert row_tuples(
        report_result(store, "queue_shift_mix"),
        "queue shifts scheduled completed cancelled agents completed_bp",
    ) == [("Sched Q", 2, 1, 1, 0, 1, 5000)]


def test_actions_exact_and_refusals(store, seeder):
    shift, swap, absence, holiday = scenario(store, seeder)
    refusals(
        store,
        "mark_holiday_observed_guard",
        ("holiday_not_due", {"holiday": holiday["code"], "as_of": "2026-04-09"}),
    )
    result = act(store, "mark_holiday_observed_guard", holiday=holiday["code"], as_of="2026-04-10")
    assert result["status"] == "observed"
    result = act(store, "close_absence_guard", absence=absence["code"], reason="returned to work")
    assert result["status"] == "closed"
    result = act(store, "reject_swap_guard", swap=swap["code"], reason="cover unavailable")
    assert result["status"] == "rejected"
    result = act(store, "cancel_shift_guard", shift=shift["code"], reason="queue closed today")
    assert result["status"] == "cancelled"
    assert status_of(store, "shift", shift["code"]) == "cancelled"
