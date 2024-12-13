"""Exact-figure scenarios for workforce insight reports and actions."""

import callline.actions_workforce_insight
import callline.reports_workforce_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    named_agent,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "forecast_interval_load_by_queue",
    "staffing_plan_horizon_by_queue",
    "adherence_weekday_kind_mix",
    "aux_category_use",
    "break_duration_bands_by_agent",
    "service_snapshot_hour_profile",
    "queue_planning_depth",
    "staffing_shrinkage_bands",
]
ACTION_NAMES = [
    "supersede_forecast_guard",
    "execute_staffing_plan_guard",
    "confirm_adherence_event_guard",
    "review_service_snapshot_guard",
]


def scenario(store, seeder):
    queue = seeder.seed("queue", name="Support")
    walk_record(store, "queue", queue, "active")
    maya = named_agent(seeder, "Maya")
    forecasts = []
    for date, interval, contacts, aht, status in [
        ("2026-02-16", "08:00", 100, 300, "published"),
        ("2026-02-16", "09:00", 50, 240, "draft"),
        ("2026-02-17", "08:00", 80, 300, "published"),
    ]:
        forecast = seeder.seed(
            "forecast",
            queue=queue["id"],
            forecast_date=date,
            interval_start=interval,
            expected_contacts=contacts,
            expected_aht_seconds=aht,
        )
        if status == "published":
            walk_record(store, "forecast", forecast, "published")
        forecasts.append(forecast)
    plans = []
    for date, required, planned, shrinkage, status in [
        ("2026-02-16", 10, 14, 10, "approved"),
        ("2026-03-01", 8, 10, 25, "draft"),
    ]:
        plan = seeder.seed(
            "staffing_plan",
            queue=queue["id"],
            plan_date=date,
            required_agents=required,
            planned_agents=planned,
            shrinkage_pct=shrinkage,
        )
        if status == "approved":
            walk_record(store, "staffing_plan", plan, "approved")
        plans.append(plan)
    events = []
    for kind, minutes, occurred, status in [
        ("late_login", 10, "2026-02-09T08:10:00+00:00", "recorded"),
        ("long_break", 20, "2026-02-09T12:00:00+00:00", "excused"),
    ]:
        event = seeder.seed(
            "adherence_event",
            agent=maya["id"],
            kind=kind,
            minutes=minutes,
            occurred_at=occurred,
        )
        if status == "excused":
            walk_record(store, "adherence_event", event, "excused")
        events.append(event)
    aux = seeder.seed("aux_code", name="Lunch", category="meal", paid=True, max_minutes=90)
    for minutes, status in [(30, "closed"), (75, "flagged")]:
        entry = seeder.seed(
            "break_entry",
            agent=maya["id"],
            aux_code=aux["id"],
            started_at="2026-02-09T12:00:00+00:00",
            ended_at="2026-02-09T13:00:00+00:00",
            minutes=minutes,
        )
        walk_record(store, "break_entry", entry, "closed")
        if status == "flagged":
            walk_record(store, "break_entry", entry, "flagged")
    snapshots = []
    for captured, offered, answered, abandoned, wait, status in [
        ("2026-02-09T08:00:00+00:00", 100, 90, 10, 20, "captured"),
        ("2026-02-09T09:00:00+00:00", 50, 40, 5, 30, "reviewed"),
    ]:
        snapshot = seeder.seed(
            "service_snapshot",
            queue=queue["id"],
            captured_at=captured,
            offered=offered,
            answered=answered,
            abandoned=abandoned,
            avg_wait_seconds=wait,
        )
        if status == "reviewed":
            walk_record(store, "service_snapshot", snapshot, "reviewed")
        snapshots.append(snapshot)
    return {
        "queue": queue,
        "maya": maya,
        "forecasts": forecasts,
        "plans": plans,
        "events": events,
        "snapshots": snapshots,
    }


def test_workforce_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "workforce")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_workforce_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    load = report_result(store, "forecast_interval_load_by_queue")
    keys = (
        "queue interval_start forecasts expected_contacts workload_seconds "
        "published draft avg_aht_x100"
    )
    assert row_tuples(load, keys) == [
        ("Support", "08:00", 2, 180, 54000, 2, 0, 30000),
        ("Support", "09:00", 1, 50, 12000, 0, 1, 24000),
    ]
    horizon = report_result(store, "staffing_plan_horizon_by_queue", as_of=AS_OF)
    keys = (
        "queue horizon plans required_agents planned_agents headroom approved "
        "executed earliest_plan_date"
    )
    assert row_tuples(horizon, keys) == [
        ("Support", "next_7d", 1, 10, 14, 4, 1, 0, "2026-02-16"),
        ("Support", "next_30d", 1, 8, 10, 2, 0, 0, "2026-03-01"),
    ]
    adherence = report_result(store, "adherence_weekday_kind_mix")
    keys = "weekday kind events minutes recorded excused confirmed agents avg_minutes_x100"
    assert row_tuples(adherence, keys) == [
        (1, "late_login", 1, 10, 1, 0, 0, 1, 1000),
        (1, "long_break", 1, 20, 0, 1, 0, 1, 2000),
    ]
    aux = report_result(store, "aux_category_use")
    keys = "category codes active_codes paid_codes breaks break_minutes flagged_breaks open_breaks"
    assert row_tuples(aux, keys) == [("meal", 1, 1, 1, 2, 105, 1, 0)]
    bands = report_result(store, "break_duration_bands_by_agent")
    keys = "agent duration_band breaks minutes flagged open_breaks longest_break"
    assert row_tuples(bands, keys) == [
        ("Maya", "16_30", 1, 30, 0, 0, 30),
        ("Maya", "over_60", 1, 75, 1, 0, 75),
    ]
    hours = report_result(store, "service_snapshot_hour_profile")
    keys = (
        "capture_hour snapshots offered answered abandoned answer_bp abandon_bp "
        "weighted_wait_seconds reviewed"
    )
    assert row_tuples(hours, keys) == [
        (8, 1, 100, 90, 10, 9000, 1000, 20, 0),
        (9, 1, 50, 40, 5, 8000, 1000, 30, 1),
    ]
    depth = report_result(store, "queue_planning_depth")
    keys = (
        "queue queue_status published_forecasts expected_contacts live_plans "
        "plan_headroom snapshots abandoned"
    )
    assert row_tuples(depth, keys) == [("Support", "active", 2, 180, 1, 4, 2, 15)]
    shrinkage = report_result(store, "staffing_shrinkage_bands")
    keys = "shrinkage_band plans required_agents planned_agents approved executed queues"
    assert row_tuples(shrinkage, keys) == [
        ("10_19", 1, 10, 14, 1, 0, 1),
        ("20_29", 1, 8, 10, 0, 0, 1),
    ]


def test_workforce_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    forecast = seeded["forecasts"][0]
    result = act(
        store, "supersede_forecast_guard", forecast=forecast["code"], reason="revised forecast"
    )
    exact(
        result,
        forecast=forecast["code"],
        forecast_date="2026-02-16",
        interval_start="08:00",
        status="superseded",
        queue=seeded["queue"]["code"],
        successors=1,
    )
    refusals(
        store,
        "supersede_forecast_guard",
        ("forecast_not_published", {"forecast": forecast["code"], "reason": "revised forecast"}),
        (
            "forecast_without_successor",
            {"forecast": seeded["forecasts"][2]["code"], "reason": "revised forecast"},
        ),
    )
    plan = seeded["plans"][0]
    refusals(
        store,
        "execute_staffing_plan_guard",
        ("plan_not_due", {"plan": plan["code"], "as_of": AS_OF, "reason": "plan day reached"}),
    )
    result = act(
        store,
        "execute_staffing_plan_guard",
        plan=plan["code"],
        as_of="2026-02-16",
        reason="plan day reached",
    )
    exact(
        result,
        plan=plan["code"],
        plan_date="2026-02-16",
        status="executed",
        queue=seeded["queue"]["code"],
        effective_agents=12,
        required_agents=10,
    )
    event = seeded["events"][0]
    result = act(
        store, "confirm_adherence_event_guard", event=event["code"], reason="verified with agent"
    )
    exact(
        result,
        event=event["code"],
        kind="late_login",
        minutes=10,
        status="confirmed",
        agent=seeded["maya"]["code"],
    )
    refusals(
        store,
        "confirm_adherence_event_guard",
        ("event_not_confirmable", {"event": event["code"], "reason": "verified with agent"}),
    )
    snapshot = seeded["snapshots"][0]
    result = act(
        store,
        "review_service_snapshot_guard",
        snapshot=snapshot["code"],
        reason="figures checked",
    )
    exact(
        result,
        snapshot=snapshot["code"],
        status="reviewed",
        queue=seeded["queue"]["code"],
        offered=100,
        answer_bp=9000,
        abandon_bp=1000,
    )
    refusals(
        store,
        "review_service_snapshot_guard",
        ("snapshot_not_captured", {"snapshot": snapshot["code"], "reason": "figures checked"}),
    )
    assert status_of(store, "service_snapshot", snapshot["code"]) == "reviewed"
