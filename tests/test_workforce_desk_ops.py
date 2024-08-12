"""Seeded exact-figure scenarios for workforce desk reports and actions.

Every report is asserted as a whole ordered list of row dicts with
hand-computed figures (basis points included), every action by its
exact payload plus the records it leaves behind, and every refusal by
its stable code with the records unchanged.
"""

import pytest

import callline.actions_workforce_desk  # registers the actions
import callline.reports_workforce_desk  # registers the reports
import callline.reports_workforce_service  # noqa: F401  (registers the reports)
from callline import records
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    move_record,
    named_agent,
    refused,
    report_result,
    status_of,
)
from harness import walk_record as walk

DESK_REPORTS = (
    "forecast_snapshot_variance_by_queue",
    "forecast_aht_load_by_queue",
    "staffing_gap_bands",
    "staffing_coverage_by_queue",
    "shrinkage_exposure_by_queue",
    "adherence_kind_mix_by_agent",
    "adherence_excused_share_by_kind",
    "aux_paid_share_by_category",
    "break_overrun_by_agent",
    "break_open_age_by_agent",
)
SERVICE_REPORTS = (
    "service_level_bands_by_queue",
    "abandon_risk_queues",
    "service_snapshot_review_backlog",
    "forecast_peak_interval_share",
    "staffing_plan_status_mix_by_queue",
    "roster_staffing_alignment_by_queue_day",
    "shift_break_allowance_by_queue",
    "adherence_shift_linkage_by_kind",
    "aux_code_headroom_by_code",
)
ACTION_NAMES = (
    "approve_staffing_plan_gap_guard",
    "excuse_adherence_event",
    "flag_break_overrun",
    "publish_forecast_supersede",
    "close_break_entry",
)
AS_OF = {"as_of": "2026-04-10T00:00:00+00:00"}


def rows(store, name, **params):
    return report_result(store, name, **params)["rows"]


def queue(seeder, name):
    return seeder.seed("queue", name=name)


def active_agent(seeder, store, name):
    who = named_agent(seeder, name)
    return walk(store, "agent", who, "training", "active")


def forecast(seeder, store, where, contacts, aht, date="2026-04-01", start="09:00", path=()):
    record = seeder.seed(
        "forecast",
        queue=where["id"],
        forecast_date=date,
        interval_start=start,
        expected_contacts=contacts,
        expected_aht_seconds=aht,
    )
    return walk(store, "forecast", record, *path) if path else record


def published(seeder, store, where, contacts, aht, **kwargs):
    return forecast(seeder, store, where, contacts, aht, path=("published",), **kwargs)


def plan(seeder, store, where, required, planned, shrinkage, date="2026-04-01", path=()):
    record = seeder.seed(
        "staffing_plan",
        queue=where["id"],
        plan_date=date,
        required_agents=required,
        planned_agents=planned,
        shrinkage_pct=shrinkage,
    )
    return walk(store, "staffing_plan", record, *path) if path else record


def snapshot(seeder, store, where, offered, answered, abandoned, wait, at, path=()):
    record = seeder.seed(
        "service_snapshot",
        queue=where["id"],
        captured_at=at,
        offered=offered,
        answered=answered,
        abandoned=abandoned,
        avg_wait_seconds=wait,
    )
    return walk(store, "service_snapshot", record, *path) if path else record


def aux(seeder, name, category, paid, maximum):
    return seeder.seed("aux_code", name=name, category=category, paid=paid, max_minutes=maximum)


def break_entry(seeder, store, who, code, minutes, started="2026-04-01T08:00:00+00:00", path=()):
    record = seeder.seed(
        "break_entry",
        agent=who["id"],
        aux_code=code["id"],
        started_at=started,
        minutes=minutes,
    )
    return walk(store, "break_entry", record, *path) if path else record


def adherence(seeder, store, who, kind, minutes, path=(), shift=None):
    values = {"agent": who["id"], "kind": kind, "minutes": minutes}
    if shift is not None:
        values["shift"] = shift["id"]
    record = seeder.seed("adherence_event", **values)
    return walk(store, "adherence_event", record, *path) if path else record


def test_registry_groups_and_alerts():
    assert_desk_registered(DESK_REPORTS + SERVICE_REPORTS, ACTION_NAMES, "workforce")
    for name in DESK_REPORTS + SERVICE_REPORTS:
        assert "CAST(" not in REPORTS[name].sql
    assert len(DESK_REPORTS) + len(SERVICE_REPORTS) == 19


def test_every_report_empty(store):
    assert_reports_empty_quiet(store, DESK_REPORTS + SERVICE_REPORTS, AS_OF["as_of"])


def seed_forecast_service(seeder, store):
    alpha, beta = queue(seeder, "Alpha"), queue(seeder, "Beta")
    published(seeder, store, alpha, 600, 300, start="09:00")
    published(seeder, store, alpha, 400, 360, start="10:00")
    forecast(seeder, store, alpha, 999, 999, start="11:00")  # draft excluded
    published(seeder, store, beta, 500, 240, start="09:00")
    published(seeder, store, beta, 500, 240, date="2026-04-02", start="09:00")
    snapshot(seeder, store, alpha, 700, 630, 35, 20, "2026-04-01T09:30:00+00:00")
    snapshot(
        seeder,
        store,
        alpha,
        500,
        400,
        50,
        40,
        "2026-04-01T10:30:00+00:00",
        path=("reviewed",),
    )
    snapshot(seeder, store, beta, 800, 760, 16, 10, "2026-04-09T09:00:00+00:00")
    return alpha, beta


def test_forecast_variance_and_load_reports(store, seeder):
    seed_forecast_service(seeder, store)
    result = report_result(store, "forecast_snapshot_variance_by_queue")
    assert result["alerts"] == 2
    assert result["rows"] == [
        {
            "queue": "Alpha",
            "intervals": 2,
            "expected": 1000,
            "snapshots": 2,
            "offered": 1200,
            "variance": 200,
            "variance_bp": 2000,
            "abs_variance_bp": 2000,
        },
        {
            "queue": "Beta",
            "intervals": 2,
            "expected": 1000,
            "snapshots": 1,
            "offered": 800,
            "variance": -200,
            "variance_bp": -2000,
            "abs_variance_bp": 2000,
        },
    ]
    assert rows(store, "forecast_aht_load_by_queue") == [
        {
            "queue": "Alpha",
            "intervals": 2,
            "expected": 1000,
            "workload_seconds": 324000,
            "avg_aht_x100": 32400,
            "peak_interval_contacts": 600,
            "peak_aht_seconds": 360,
        },
        {
            "queue": "Beta",
            "intervals": 2,
            "expected": 1000,
            "workload_seconds": 240000,
            "avg_aht_x100": 24000,
            "peak_interval_contacts": 500,
            "peak_aht_seconds": 240,
        },
    ]
    peak = report_result(store, "forecast_peak_interval_share")
    assert peak["alerts"] == 1
    assert peak["rows"] == [
        {
            "queue": "Alpha",
            "intervals": 2,
            "expected": 1000,
            "peak_contacts": 600,
            "peak_share_bp": 6000,
            "forecast_days": 1,
            "first_date": "2026-04-01",
            "last_date": "2026-04-01",
        },
        {
            "queue": "Beta",
            "intervals": 2,
            "expected": 1000,
            "peak_contacts": 500,
            "peak_share_bp": 5000,
            "forecast_days": 2,
            "first_date": "2026-04-01",
            "last_date": "2026-04-02",
        },
    ]


def test_service_level_and_abandon_reports(store, seeder):
    seed_forecast_service(seeder, store)
    bands = report_result(store, "service_level_bands_by_queue")
    assert bands["alerts"] == 1
    assert bands["rows"] == [
        {
            "queue": "Alpha",
            "snapshots": 2,
            "offered": 1200,
            "answered": 1030,
            "abandoned": 85,
            "unaccounted": 85,
            "answer_bp": 8583,
            "abandon_bp": 708,
            "avg_wait_x100": 2833,
            "worst_wait_seconds": 40,
        },
        {
            "queue": "Beta",
            "snapshots": 1,
            "offered": 800,
            "answered": 760,
            "abandoned": 16,
            "unaccounted": 24,
            "answer_bp": 9500,
            "abandon_bp": 200,
            "avg_wait_x100": 1000,
            "worst_wait_seconds": 10,
        },
    ]
    assert rows(store, "abandon_risk_queues") == [
        {
            "queue": "Alpha",
            "snapshots": 2,
            "offered": 1200,
            "abandoned": 85,
            "abandon_bp": 708,
            "worst_snapshot_bp": 1000,
            "severe_snapshots": 1,
            "worst_wait_seconds": 40,
        },
    ]
    backlog = report_result(store, "service_snapshot_review_backlog", **AS_OF)
    assert backlog["alerts"] == 1
    assert backlog["rows"] == [
        {
            "queue": "Alpha",
            "snapshots": 2,
            "captured": 1,
            "reviewed": 1,
            "stale_over_7d": 1,
            "oldest_captured_days": 8,
        },
        {
            "queue": "Beta",
            "snapshots": 1,
            "captured": 1,
            "reviewed": 0,
            "stale_over_7d": 0,
            "oldest_captured_days": 0,
        },
    ]


def seed_staffing(seeder, store):
    alpha, beta, gamma = queue(seeder, "Alpha"), queue(seeder, "Beta"), queue(seeder, "Gamma")
    plan(seeder, store, alpha, 10, 12, 10, path=("approved",))
    plan(seeder, store, alpha, 8, 8, 0, date="2026-04-02", path=("approved", "executed"))
    plan(seeder, store, alpha, 5, 6, 10, date="2026-04-03")  # draft
    plan(seeder, store, beta, 10, 15, 20, path=("approved",))
    plan(seeder, store, beta, 5, 8, 25, date="2026-04-02", path=("approved",))
    plan(
        seeder,
        store,
        gamma,
        4,
        5,
        0,
        path=("approved", "executed", "superseded"),
    )
    return alpha, beta, gamma


def test_staffing_gap_coverage_and_shrinkage_reports(store, seeder):
    seed_staffing(seeder, store)
    assert rows(store, "staffing_gap_bands") == [
        {"band": "exact", "plans": 1, "required": 8, "planned": 8, "gap": 0, "worst_gap": 0},
        {"band": "lean", "plans": 1, "required": 10, "planned": 12, "gap": 2, "worst_gap": 2},
        {"band": "padded", "plans": 2, "required": 15, "planned": 23, "gap": 8, "worst_gap": 3},
    ]
    assert rows(store, "staffing_coverage_by_queue") == [
        {
            "queue": "Alpha",
            "plans": 2,
            "required": 18,
            "planned": 20,
            "effective": 18,
            "shortfall": 0,
            "coverage_bp": 10000,
            "worst_gap": 0,
        },
        {
            "queue": "Beta",
            "plans": 2,
            "required": 15,
            "planned": 23,
            "effective": 18,
            "shortfall": -3,
            "coverage_bp": 12000,
            "worst_gap": 3,
        },
    ]
    exposure = report_result(store, "shrinkage_exposure_by_queue")
    assert exposure["alerts"] == 1
    assert exposure["rows"] == [
        {
            "queue": "Beta",
            "plans": 2,
            "planned": 23,
            "exposed_agents_x100": 500,
            "avg_shrinkage_x100": 2250,
            "max_shrinkage_pct": 25,
            "high_shrinkage_plans": 1,
        },
        {
            "queue": "Alpha",
            "plans": 2,
            "planned": 20,
            "exposed_agents_x100": 120,
            "avg_shrinkage_x100": 500,
            "max_shrinkage_pct": 10,
            "high_shrinkage_plans": 0,
        },
    ]


def test_staffing_plan_status_mix_report(store, seeder):
    seed_staffing(seeder, store)
    mix = report_result(store, "staffing_plan_status_mix_by_queue")
    assert mix["alerts"] == 1
    assert mix["rows"] == [
        {
            "queue": "Alpha",
            "plans": 3,
            "draft": 1,
            "approved": 1,
            "executed": 1,
            "superseded": 0,
            "live_bp": 6666,
            "latest_plan_date": "2026-04-03",
        },
        {
            "queue": "Beta",
            "plans": 2,
            "draft": 0,
            "approved": 2,
            "executed": 0,
            "superseded": 0,
            "live_bp": 10000,
            "latest_plan_date": "2026-04-02",
        },
        {
            "queue": "Gamma",
            "plans": 1,
            "draft": 0,
            "approved": 0,
            "executed": 0,
            "superseded": 1,
            "live_bp": 0,
            "latest_plan_date": "2026-04-01",
        },
    ]


def test_roster_staffing_alignment_report(store, seeder):
    alpha, beta = queue(seeder, "Alpha"), queue(seeder, "Beta")
    plan(seeder, store, alpha, 10, 12, 10, path=("approved",))
    plan(seeder, store, beta, 10, 15, 20, path=("approved",))
    pattern = seeder.seed("shift_pattern", name="Early")
    for index in range(9):
        who = named_agent(seeder, f"alpha{index}")
        entry = seeder.seed(
            "roster_entry",
            agent=who["id"],
            pattern=pattern["id"],
            work_date="2026-04-01",
            queue=alpha["id"],
        )
        move_record(store, "roster_entry", entry, "published")
    for index in range(12):
        who = named_agent(seeder, f"beta{index}")
        entry = seeder.seed(
            "roster_entry",
            agent=who["id"],
            pattern=pattern["id"],
            work_date="2026-04-01",
            queue=beta["id"],
        )
        path = ("published", "worked") if index < 2 else ("published",)
        walk(store, "roster_entry", entry, *path)
    draft = named_agent(seeder, "drafty")
    seeder.seed(
        "roster_entry",
        agent=draft["id"],
        pattern=pattern["id"],
        work_date="2026-04-01",
        queue=alpha["id"],
    )  # planned roster excluded
    result = report_result(store, "roster_staffing_alignment_by_queue_day")
    assert result["alerts"] == 1
    assert result["rows"] == [
        {
            "queue": "Alpha",
            "work_date": "2026-04-01",
            "rostered": 9,
            "worked": 0,
            "required": 10,
            "planned": 12,
            "roster_gap": -3,
            "roster_bp": 7500,
            "required_shortfall": 1,
        },
        {
            "queue": "Beta",
            "work_date": "2026-04-01",
            "rostered": 12,
            "worked": 2,
            "required": 10,
            "planned": 15,
            "roster_gap": -3,
            "roster_bp": 8000,
            "required_shortfall": -2,
        },
    ]


def shift(seeder, store, who, where, starts, ends, breaks, path=()):
    record = seeder.seed(
        "shift",
        agent=who["id"],
        queue=where["id"],
        starts_at=starts,
        ends_at=ends,
        planned_break_minutes=breaks,
    )
    return walk(store, "shift", record, *path) if path else record


def test_shift_break_allowance_report(store, seeder):
    alpha, beta = queue(seeder, "Alpha"), queue(seeder, "Beta")
    ada = active_agent(seeder, store, "ada")
    ben = active_agent(seeder, store, "ben")
    cy = active_agent(seeder, store, "cy")
    dee = active_agent(seeder, store, "dee")
    eli = active_agent(seeder, store, "eli")
    day = "2026-04-01T"
    shift(seeder, store, ada, alpha, day + "08:00:00+00:00", day + "16:00:00+00:00", 60)
    shift(seeder, store, ben, alpha, day + "08:00:00+00:00", day + "12:00:00+00:00", 30)
    shift(
        seeder,
        store,
        cy,
        beta,
        day + "09:00:00+00:00",
        day + "17:00:00+00:00",
        45,
        path=("in_progress", "completed"),
    )
    shift(seeder, store, dee, beta, day + "09:00:00+00:00", day + "13:00:00+00:00", 15)
    shift(
        seeder,
        store,
        eli,
        beta,
        day + "08:00:00+00:00",
        day + "20:00:00+00:00",
        99,
        path=("cancelled",),
    )
    result = report_result(store, "shift_break_allowance_by_queue")
    assert result["alerts"] == 2
    assert result["rows"] == [
        {
            "queue": "Alpha",
            "shifts": 2,
            "agents": 2,
            "break_minutes": 90,
            "shift_minutes": 720,
            "break_bp": 1250,
            "long_shifts": 1,
            "avg_break_x100": 4500,
        },
        {
            "queue": "Beta",
            "shifts": 2,
            "agents": 2,
            "break_minutes": 60,
            "shift_minutes": 720,
            "break_bp": 833,
            "long_shifts": 1,
            "avg_break_x100": 3000,
        },
    ]


def seed_adherence(seeder, store):
    ada = active_agent(seeder, store, "ada")
    ben = active_agent(seeder, store, "ben")
    where = queue(seeder, "Alpha")
    ada_shift = shift(
        seeder,
        store,
        ada,
        where,
        "2026-04-01T08:00:00+00:00",
        "2026-04-01T16:00:00+00:00",
        60,
    )
    ben_shift = shift(
        seeder,
        store,
        ben,
        where,
        "2026-04-01T08:00:00+00:00",
        "2026-04-01T16:00:00+00:00",
        60,
    )
    confirmed = ("excused", "confirmed")
    adherence(seeder, store, ada, "late_login", 30, path=confirmed, shift=ada_shift)
    adherence(seeder, store, ada, "late_login", 10, path=confirmed)
    adherence(seeder, store, ada, "long_break", 20, path=confirmed)
    adherence(seeder, store, ben, "late_login", 50, path=confirmed, shift=ben_shift)
    adherence(seeder, store, ben, "aux_overrun", 15)
    adherence(seeder, store, ben, "early_logout", 25, path=("excused",))
    adherence(seeder, store, ada, "aux_overrun", 5)
    return ada, ben


def test_adherence_mix_and_excused_share_reports(store, seeder):
    seed_adherence(seeder, store)
    assert rows(store, "adherence_kind_mix_by_agent") == [
        {
            "agent": "ben",
            "kind": "late_login",
            "events": 1,
            "minutes": 50,
            "worst_minutes": 50,
            "share_bp": 10000,
        },
        {
            "agent": "ada",
            "kind": "late_login",
            "events": 2,
            "minutes": 40,
            "worst_minutes": 30,
            "share_bp": 6666,
        },
        {
            "agent": "ada",
            "kind": "long_break",
            "events": 1,
            "minutes": 20,
            "worst_minutes": 20,
            "share_bp": 3333,
        },
    ]
    share = report_result(store, "adherence_excused_share_by_kind")
    assert share["alerts"] == 1
    assert share["rows"] == [
        {
            "kind": "late_login",
            "events": 3,
            "recorded": 0,
            "excused": 0,
            "confirmed": 3,
            "confirmed_minutes": 90,
            "excused_bp": 0,
        },
        {
            "kind": "long_break",
            "events": 1,
            "recorded": 0,
            "excused": 0,
            "confirmed": 1,
            "confirmed_minutes": 20,
            "excused_bp": 0,
        },
        {
            "kind": "aux_overrun",
            "events": 2,
            "recorded": 2,
            "excused": 0,
            "confirmed": 0,
            "confirmed_minutes": 0,
            "excused_bp": 0,
        },
        {
            "kind": "early_logout",
            "events": 1,
            "recorded": 0,
            "excused": 1,
            "confirmed": 0,
            "confirmed_minutes": 0,
            "excused_bp": 10000,
        },
    ]


def test_adherence_shift_linkage_report(store, seeder):
    seed_adherence(seeder, store)
    result = report_result(store, "adherence_shift_linkage_by_kind")
    assert result["alerts"] == 4
    assert result["rows"] == [
        {
            "kind": "early_logout",
            "events": 1,
            "linked": 0,
            "unlinked": 1,
            "linked_bp": 0,
            "minutes": 25,
            "unlinked_minutes": 25,
        },
        {
            "kind": "aux_overrun",
            "events": 2,
            "linked": 0,
            "unlinked": 2,
            "linked_bp": 0,
            "minutes": 20,
            "unlinked_minutes": 20,
        },
        {
            "kind": "long_break",
            "events": 1,
            "linked": 0,
            "unlinked": 1,
            "linked_bp": 0,
            "minutes": 20,
            "unlinked_minutes": 20,
        },
        {
            "kind": "late_login",
            "events": 3,
            "linked": 2,
            "unlinked": 1,
            "linked_bp": 6666,
            "minutes": 90,
            "unlinked_minutes": 10,
        },
    ]


def seed_breaks(seeder, store):
    ada = active_agent(seeder, store, "ada")
    ben = active_agent(seeder, store, "ben")
    meal = aux(seeder, "Meal", "rest", True, 30)
    personal = aux(seeder, "Personal", "rest", False, 20)
    training = aux(seeder, "Training", "work", True, 60)
    aux(seeder, "Unused", "work", False, 15)
    break_entry(seeder, store, ada, meal, 30, path=("closed",))
    break_entry(seeder, store, ada, personal, 16, path=("closed",))
    break_entry(seeder, store, ben, meal, 15, path=("closed",))
    break_entry(seeder, store, ben, training, 60, path=("closed", "flagged"))
    break_entry(seeder, store, ben, personal, 10, path=("closed",))
    return ada, ben, meal, personal


def test_aux_paid_share_and_headroom_reports(store, seeder):
    seed_breaks(seeder, store)
    assert rows(store, "aux_paid_share_by_category") == [
        {
            "category": "rest",
            "codes": 2,
            "breaks": 4,
            "minutes": 71,
            "paid_minutes": 45,
            "unpaid_minutes": 26,
            "paid_bp": 6338,
        },
        {
            "category": "work",
            "codes": 2,
            "breaks": 1,
            "minutes": 60,
            "paid_minutes": 60,
            "unpaid_minutes": 0,
            "paid_bp": 10000,
        },
    ]
    headroom = report_result(store, "aux_code_headroom_by_code")
    assert headroom["alerts"] == 2
    assert headroom["rows"] == [
        {
            "aux_code": "Training",
            "category": "work",
            "paid": 1,
            "max_minutes": 60,
            "breaks": 1,
            "minutes": 60,
            "avg_minutes_x100": 6000,
            "utilisation_bp": 10000,
            "at_limit": 1,
        },
        {
            "aux_code": "Meal",
            "category": "rest",
            "paid": 1,
            "max_minutes": 30,
            "breaks": 2,
            "minutes": 45,
            "avg_minutes_x100": 2250,
            "utilisation_bp": 7500,
            "at_limit": 1,
        },
        {
            "aux_code": "Personal",
            "category": "rest",
            "paid": 0,
            "max_minutes": 20,
            "breaks": 2,
            "minutes": 26,
            "avg_minutes_x100": 1300,
            "utilisation_bp": 6500,
            "at_limit": 0,
        },
        {
            "aux_code": "Unused",
            "category": "work",
            "paid": 0,
            "max_minutes": 15,
            "breaks": 0,
            "minutes": 0,
            "avg_minutes_x100": None,
            "utilisation_bp": None,
            "at_limit": 0,
        },
    ]


def test_break_overrun_and_open_age_reports(store, seeder):
    ada, ben, meal, personal = seed_breaks(seeder, store)
    overrun = report_result(store, "break_overrun_by_agent")
    assert overrun["alerts"] == 2
    assert overrun["rows"] == [
        {
            "agent": "ada",
            "breaks": 2,
            "minutes": 46,
            "limit_minutes": 50,
            "headroom_minutes": 4,
            "near_limit": 2,
            "at_limit": 1,
            "flagged": 0,
            "utilisation_bp": 9200,
        },
        {
            "agent": "ben",
            "breaks": 3,
            "minutes": 85,
            "limit_minutes": 110,
            "headroom_minutes": 25,
            "near_limit": 1,
            "at_limit": 1,
            "flagged": 1,
            "utilisation_bp": 7727,
        },
    ]
    break_entry(seeder, store, ada, meal, 30, started="2026-04-01T08:00:00+00:00")
    break_entry(seeder, store, ada, personal, 15, started="2026-04-01T11:00:00+00:00")
    break_entry(seeder, store, ben, meal, 20, started="2026-04-01T10:30:00+00:00")
    age = report_result(store, "break_open_age_by_agent", as_of="2026-04-01T12:00:00+00:00")
    assert age["alerts"] == 1
    assert age["rows"] == [
        {
            "agent": "ada",
            "open_breaks": 2,
            "planned_minutes": 45,
            "stale_over_2h": 1,
            "aged_1_to_2h": 1,
            "oldest_age_hours": 4,
        },
        {
            "agent": "ben",
            "open_breaks": 1,
            "planned_minutes": 20,
            "stale_over_2h": 0,
            "aged_1_to_2h": 1,
            "oldest_age_hours": 1,
        },
    ]


def test_approve_staffing_plan_gap_guard(store, seeder):
    alpha = queue(seeder, "Alpha")
    published(seeder, store, alpha, 600, 300)
    draft = plan(seeder, store, alpha, 10, 12, 10)
    refused(
        "staffing_gap_too_wide",
        act,
        store,
        "approve_staffing_plan_gap_guard",
        plan=draft["code"],
        max_gap=1,
    )
    assert status_of(store, "staffing_plan", draft["code"]) == "draft"
    assert act(store, "approve_staffing_plan_gap_guard", plan=draft["code"], max_gap=2) == {
        "plan": draft["code"],
        "queue": alpha["code"],
        "plan_date": "2026-04-01",
        "required": 10,
        "planned": 12,
        "effective": 10,
        "gap": 2,
    }
    assert status_of(store, "staffing_plan", draft["code"]) == "approved"
    refused(
        "plan_not_draft",
        act,
        store,
        "approve_staffing_plan_gap_guard",
        plan=draft["code"],
        max_gap=2,
    )
    assert status_of(store, "staffing_plan", draft["code"]) == "approved"


def test_approve_staffing_plan_gap_guard_refusals(store, seeder):
    alpha, beta = queue(seeder, "Alpha"), queue(seeder, "Beta")
    short = plan(seeder, store, alpha, 10, 10, 20)
    refused(
        "staffing_gap",
        act,
        store,
        "approve_staffing_plan_gap_guard",
        plan=short["code"],
        max_gap=5,
    )
    assert status_of(store, "staffing_plan", short["code"]) == "draft"
    uncovered = plan(seeder, store, beta, 5, 6, 10)
    refused(
        "forecast_not_published",
        act,
        store,
        "approve_staffing_plan_gap_guard",
        plan=uncovered["code"],
        max_gap=5,
    )
    assert status_of(store, "staffing_plan", uncovered["code"]) == "draft"
    refused(
        "not_found",
        act,
        store,
        "approve_staffing_plan_gap_guard",
        plan="STF-9999",
        max_gap=5,
    )


def test_excuse_adherence_event(store, seeder):
    ada = active_agent(seeder, store, "ada")
    event = adherence(seeder, store, ada, "late_login", 20)
    refused(
        "adherence_over_excuse_cap",
        act,
        store,
        "excuse_adherence_event",
        event=event["code"],
        max_minutes=15,
        reason="traffic",
    )
    assert status_of(store, "adherence_event", event["code"]) == "recorded"
    assert act(
        store,
        "excuse_adherence_event",
        event=event["code"],
        max_minutes=20,
        reason="traffic",
    ) == {
        "event": event["code"],
        "agent": ada["code"],
        "kind": "late_login",
        "minutes": 20,
        "max_minutes": 20,
    }
    assert status_of(store, "adherence_event", event["code"]) == "excused"
    refused(
        "adherence_not_recorded",
        act,
        store,
        "excuse_adherence_event",
        event=event["code"],
        max_minutes=20,
        reason="again",
    )
    assert status_of(store, "adherence_event", event["code"]) == "excused"


def test_excuse_adherence_event_inactive_agent(store, seeder):
    rookie = named_agent(seeder, "rookie")  # still an applicant
    event = adherence(seeder, store, rookie, "early_logout", 10)
    refused(
        "agent_not_active",
        act,
        store,
        "excuse_adherence_event",
        event=event["code"],
        max_minutes=30,
        reason="family",
    )
    assert status_of(store, "adherence_event", event["code"]) == "recorded"
    confirmed = adherence(seeder, store, rookie, "late_login", 10, path=("excused", "confirmed"))
    refused(
        "adherence_not_recorded",
        act,
        store,
        "excuse_adherence_event",
        event=confirmed["code"],
        max_minutes=30,
        reason="late",
    )
    assert status_of(store, "adherence_event", confirmed["code"]) == "confirmed"


def test_flag_break_overrun(store, seeder):
    ada = active_agent(seeder, store, "ada")
    meal = aux(seeder, "Meal", "rest", True, 30)
    near = break_entry(seeder, store, ada, meal, 24, path=("closed",))
    assert act(store, "flag_break_overrun", entry=near["code"], reason="review") == {
        "entry": near["code"],
        "agent": ada["code"],
        "aux_code": meal["code"],
        "minutes": 24,
        "max_minutes": 30,
        "utilisation_bp": 8000,
    }
    assert status_of(store, "break_entry", near["code"]) == "flagged"
    refused(
        "break_not_closed",
        act,
        store,
        "flag_break_overrun",
        entry=near["code"],
        reason="again",
    )
    assert status_of(store, "break_entry", near["code"]) == "flagged"


def test_flag_break_overrun_refusals(store, seeder):
    ada = active_agent(seeder, store, "ada")
    meal = aux(seeder, "Meal", "rest", True, 30)
    within = break_entry(seeder, store, ada, meal, 15, path=("closed",))
    refused(
        "break_within_limit",
        act,
        store,
        "flag_break_overrun",
        entry=within["code"],
        reason="review",
    )
    assert status_of(store, "break_entry", within["code"]) == "closed"
    still_open = break_entry(seeder, store, ada, meal, 30)
    refused(
        "break_not_closed",
        act,
        store,
        "flag_break_overrun",
        entry=still_open["code"],
        reason="review",
    )
    assert status_of(store, "break_entry", still_open["code"]) == "open"


def test_publish_forecast_supersede(store, seeder):
    alpha = queue(seeder, "Alpha")
    oldest = published(seeder, store, alpha, 400, 300, date="2026-03-31")
    older = published(seeder, store, alpha, 500, 300, date="2026-04-01")
    other = published(seeder, store, alpha, 700, 300, start="10:00")
    future = published(seeder, store, alpha, 800, 300, date="2026-04-03")
    draft = forecast(seeder, store, alpha, 600, 320, date="2026-04-02")
    assert act(store, "publish_forecast_supersede", forecast=draft["code"]) == {
        "forecast": draft["code"],
        "queue": alpha["code"],
        "forecast_date": "2026-04-02",
        "interval_start": "09:00",
        "expected_contacts": 600,
        "superseded": [oldest["code"], older["code"]],
    }
    assert status_of(store, "forecast", draft["code"]) == "published"
    assert status_of(store, "forecast", oldest["code"]) == "superseded"
    assert status_of(store, "forecast", older["code"]) == "superseded"
    assert status_of(store, "forecast", other["code"]) == "published"
    assert status_of(store, "forecast", future["code"]) == "published"
    refused(
        "forecast_not_draft",
        act,
        store,
        "publish_forecast_supersede",
        forecast=draft["code"],
    )
    assert status_of(store, "forecast", draft["code"]) == "published"


def test_publish_forecast_supersede_empty_refusal(store, seeder):
    alpha = queue(seeder, "Alpha")
    empty = forecast(seeder, store, alpha, 0, 300)
    refused(
        "forecast_empty",
        act,
        store,
        "publish_forecast_supersede",
        forecast=empty["code"],
    )
    assert status_of(store, "forecast", empty["code"]) == "draft"
    refused("not_found", act, store, "publish_forecast_supersede", forecast="FOR-9999")


def test_close_break_entry(store, seeder):
    ada = active_agent(seeder, store, "ada")
    meal = aux(seeder, "Meal", "rest", True, 30)
    entry = break_entry(seeder, store, ada, meal, 0)
    refused(
        "break_limit",
        act,
        store,
        "close_break_entry",
        entry=entry["code"],
        ended_at="2026-04-01T08:31:00+00:00",
        minutes=31,
    )
    unchanged = records.get_record(store, "break_entry", entry["code"])
    assert unchanged["status"] == "open" and unchanged["minutes"] == 0
    assert unchanged["ended_at"] is None
    refused(
        "break_ends_before_start",
        act,
        store,
        "close_break_entry",
        entry=entry["code"],
        ended_at="2026-04-01T07:59:00+00:00",
        minutes=10,
    )
    assert status_of(store, "break_entry", entry["code"]) == "open"
    assert act(
        store,
        "close_break_entry",
        entry=entry["code"],
        ended_at="2026-04-01T08:25:00+00:00",
        minutes=25,
    ) == {
        "entry": entry["code"],
        "agent": ada["code"],
        "aux_code": meal["code"],
        "minutes": 25,
        "max_minutes": 30,
        "ended_at": "2026-04-01T08:25:00+00:00",
    }
    closed = records.get_record(store, "break_entry", entry["code"])
    assert closed["status"] == "closed" and closed["minutes"] == 25
    refused(
        "break_not_open",
        act,
        store,
        "close_break_entry",
        entry=entry["code"],
        ended_at="2026-04-01T08:26:00+00:00",
        minutes=26,
    )
    assert records.get_record(store, "break_entry", entry["code"])["minutes"] == 25
