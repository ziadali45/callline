"""Exact-figure scenarios for people insight reports and actions."""

import callline.actions_people_insight
import callline.reports_people_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "agent_site_employment_mix",
    "team_location_load",
    "agent_skill_certification_window",
    "shift_pattern_break_load",
    "roster_horizon_by_queue",
    "agent_assignment_depth",
    "team_queue_role_coverage",
    "agent_hire_cohort_status",
]
ACTION_NAMES = [
    "start_training_guard",
    "return_from_leave_guard",
    "expire_agent_skill_guard",
    "cancel_roster_entry_guard",
]


def make_agent(store, seeder, name, status="active", **values):
    agent = seeder.seed(
        "agent", name=name, email=f"{name}@example.test", employee_no=name, **values
    )
    if status == "training":
        walk_record(store, "agent", agent, "training")
    elif status == "active":
        walk_record(store, "agent", agent, "training", "active")
    elif status == "on_leave":
        walk_record(store, "agent", agent, "training", "active", "on_leave")
    elif status == "exited":
        walk_record(store, "agent", agent, "exited")
    return agent


def scenario(store, seeder):
    north = seeder.seed("site", name="North")
    queue = seeder.seed("queue", name="Support")
    maya = make_agent(
        store,
        seeder,
        "Maya",
        site=north["id"],
        hired_on="2024-01-01",
        employment="full_time",
        languages="en",
    )
    omar = make_agent(
        store,
        seeder,
        "Omar",
        status="on_leave",
        site=north["id"],
        hired_on="2024-06-01",
        employment="part_time",
        languages="ar",
    )
    ana = make_agent(
        store,
        seeder,
        "Ana",
        status="applicant",
        hired_on="2026-01-01",
        employment="contractor",
        languages="es",
    )
    team = seeder.seed("team", name="Alpha", queue=queue["id"], max_size=10, location="North")
    walk_record(store, "team", team, "active")
    for agent, role, status in [(maya, "team_lead", "active"), (omar, "agent", "left")]:
        member = seeder.seed(
            "team_member",
            team=team["id"],
            agent=agent["id"],
            role=role,
            joined_on="2026-01-01",
        )
        if status == "left":
            walk_record(store, "team_member", member, "left")
    skill = seeder.seed("skill", name="Billing")
    walk_record(store, "skill", skill, "active")
    held = []
    for agent, level, expires in [(maya, 5, "2026-03-01"), (omar, 3, "2026-01-01")]:
        record = seeder.seed(
            "agent_skill",
            agent=agent["id"],
            skill=skill["id"],
            level=level,
            certified_on="2025-01-01",
            expires_on=expires,
        )
        held.append(record)
    pattern = seeder.seed(
        "shift_pattern",
        name="Early",
        start_time="08:00",
        end_time="16:00",
        break_minutes=30,
        days="mon-fri",
    )
    walk_record(store, "shift_pattern", pattern, "active")
    entries = []
    for agent, work_date, status in [
        (maya, "2026-02-20", "published"),
        (omar, "2026-02-16", "planned"),
        (maya, "2026-02-10", "worked"),
    ]:
        entry = seeder.seed(
            "roster_entry",
            agent=agent["id"],
            pattern=pattern["id"],
            work_date=work_date,
            queue=queue["id"],
        )
        if status == "published":
            walk_record(store, "roster_entry", entry, "published")
        elif status == "worked":
            walk_record(store, "roster_entry", entry, "published", "worked")
        entries.append(entry)
    return {
        "north": north,
        "queue": queue,
        "maya": maya,
        "omar": omar,
        "ana": ana,
        "team": team,
        "held": held,
        "entries": entries,
    }


def test_people_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "people")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_people_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    mix = report_result(store, "agent_site_employment_mix")
    keys = (
        "site employment agents active_agents training_agents on_leave_agents "
        "exited_agents active_bp"
    )
    assert row_tuples(mix, keys) == [
        ("North", "full_time", 1, 1, 0, 0, 0, 10000),
        ("North", "part_time", 1, 0, 0, 1, 0, 0),
        ("no-site", "contractor", 1, 0, 0, 0, 0, 0),
    ]
    load = report_result(store, "team_location_load")
    keys = "location teams capacity memberships active_members left_members active_teams fill_bp"
    assert row_tuples(load, keys) == [("North", 1, 10, 2, 1, 1, 1, 1000)]
    window = report_result(store, "agent_skill_certification_window", as_of=AS_OF)
    keys = (
        "skill holders active_holders expert_holders past_expiry expiring_30d "
        "no_expiry avg_level_x100"
    )
    assert row_tuples(window, keys) == [("Billing", 2, 2, 1, 1, 1, 0, 400)]
    breaks = report_result(store, "shift_pattern_break_load")
    keys = (
        "pattern pattern_status break_minutes roster_entries upcoming_entries "
        "worked_entries absent_entries agents worked_break_minutes"
    )
    assert row_tuples(breaks, keys) == [("Early", "active", 30, 3, 2, 1, 0, 2, 30)]
    horizon = report_result(store, "roster_horizon_by_queue", as_of=AS_OF)
    keys = "queue horizon entries agents planned published worked absent earliest_work_date"
    assert row_tuples(horizon, keys) == [
        ("Support", "past", 1, 1, 0, 0, 1, 0, "2026-02-10"),
        ("Support", "next_7d", 2, 2, 1, 1, 0, 0, "2026-02-16"),
    ]
    depth = report_result(store, "agent_assignment_depth")
    keys = (
        "agent agent_status active_teams active_skills max_skill_level "
        "upcoming_roster assigned_seats assigned_extensions"
    )
    assert row_tuples(depth, keys) == [
        ("Maya", "active", 1, 1, 5, 1, 0, 0),
        ("Omar", "on_leave", 0, 1, 3, 1, 0, 0),
        ("Ana", "applicant", 0, 0, 0, 0, 0, 0),
    ]
    coverage = report_result(store, "team_queue_role_coverage")
    keys = "queue teams memberships team_leads seniors qa_members agents capacity"
    assert row_tuples(coverage, keys) == [("Support", 1, 2, 1, 0, 0, 0, 10)]
    cohort = report_result(store, "agent_hire_cohort_status")
    keys = (
        "hire_year agents active_agents training_agents on_leave_agents "
        "exited_agents applicants exited_bp employment_types"
    )
    assert row_tuples(cohort, keys) == [
        ("2024", 2, 1, 0, 1, 0, 0, 0, 2),
        ("2026", 1, 0, 0, 0, 0, 1, 0, 1),
    ]


def test_people_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    ana = seeded["ana"]
    refusals(
        store,
        "start_training_guard",
        ("agent_without_placement", {"agent": ana["code"], "reason": "placement ready"}),
    )
    member = seeder.seed(
        "team_member",
        team=seeded["team"]["id"],
        agent=ana["id"],
        role="agent",
        joined_on="2026-02-01",
    )
    result = act(store, "start_training_guard", agent=ana["code"], reason="placement ready")
    exact(
        result,
        agent=ana["code"],
        name="Ana",
        status="training",
        employment="contractor",
        active_teams=1,
    )
    omar = seeded["omar"]
    result = act(
        store,
        "return_from_leave_guard",
        agent=omar["code"],
        as_of=AS_OF,
        reason="fit to return",
    )
    exact(result, agent=omar["code"], name="Omar", status="active", upcoming_roster=1)
    refusals(
        store,
        "return_from_leave_guard",
        ("agent_not_on_leave", {"agent": omar["code"], "as_of": AS_OF, "reason": "fit to return"}),
    )
    held = seeded["held"][1]
    result = act(
        store,
        "expire_agent_skill_guard",
        agent_skill=held["code"],
        as_of=AS_OF,
        reason="certification lapsed",
    )
    assert result["status"] == "expired"
    assert result["level"] == 3
    assert result["days_past_expiry"] == 45
    refusals(
        store,
        "expire_agent_skill_guard",
        (
            "skill_not_yet_expired",
            {
                "agent_skill": seeded["held"][0]["code"],
                "as_of": AS_OF,
                "reason": "certification lapsed",
            },
        ),
        (
            "skill_not_active",
            {"agent_skill": held["code"], "as_of": AS_OF, "reason": "certification lapsed"},
        ),
    )
    entry = seeded["entries"][0]
    result = act(
        store,
        "cancel_roster_entry_guard",
        entry=entry["code"],
        as_of=AS_OF,
        reason="cover arranged",
    )
    exact(
        result,
        entry=entry["code"],
        work_date="2026-02-20",
        status="cancelled",
        agent=seeded["maya"]["code"],
        days_ahead=5,
    )
    refusals(
        store,
        "cancel_roster_entry_guard",
        (
            "roster_not_cancellable",
            {"entry": entry["code"], "as_of": AS_OF, "reason": "cover arranged"},
        ),
        (
            "roster_not_cancellable",
            {"entry": seeded["entries"][2]["code"], "as_of": AS_OF, "reason": "cover arranged"},
        ),
    )
    assert status_of(store, "roster_entry", entry["code"]) == "cancelled"
    assert member["status"] == "active"
