"""Exact-figure scenarios for scheduling depth reports."""

import callline.reports_scheduling_depth  # noqa: F401
from harness import assert_reports_empty_quiet, named_agent, report_result, walk_record

REPORT_NAMES = [
    "shift_agent_load",
    "swap_requester_load",
    "absence_agent_load",
    "leave_agent_load",
    "overtime_agent_load",
    "holiday_paid_mix",
    "queue_absence_depth",
    "agent_leave_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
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
    walk_record(store, "shift", shift, "in_progress", "completed")
    seeder.seed("shift_swap", shift=shift["id"], requester=maya["id"], cover=ben["id"])
    seeder.seed("absence", agent=maya["id"], kind="sick", absence_date="2026-04-07")
    leave = seeder.seed(
        "leave_request",
        agent=maya["id"],
        kind="annual",
        starts_on="2026-05-01",
        ends_on="2026-05-05",
        days=5,
    )
    walk_record(store, "leave_request", leave, "approved")
    seeder.seed(
        "overtime_request",
        agent=maya["id"],
        work_date="2026-04-08",
        hours=4,
        rate_multiplier_pct=50,
        reason="peak",
    )
    seeder.seed("holiday", name="Spring", holiday_date="2026-04-10", paid=True)
    for name in REPORT_NAMES:
        assert report_result(store, name)["rows"], name
    assert report_result(store, "agent_leave_depth")["rows"][0]["leave_days"] == 5
