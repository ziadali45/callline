"""Second variant scenario exact tests for the people group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_people_variant_ops import seed_people_variant


def seed_people_variant2(seeder, store):
    seed_people_variant(seeder, store)

    fay = seeder.seed(
        "agent",
        name="Fay",
        email="fay@example.test",
        employee_no="E-FAY",
        hired_on="2023-05-08",
        languages="en,de",
        employment="full_time",
    )
    gil = seeder.seed(
        "agent",
        name="Gil",
        email="gil@example.test",
        employee_no="E-GIL",
        hired_on="2024-09-02",
        languages="en",
        employment="full_time",
    )
    hal = seeder.seed(
        "agent",
        name="Hal",
        email="hal@example.test",
        employee_no="E-HAL",
        hired_on="2025-02-03",
        languages="en,es",
        employment="part_time",
    )
    for agent in (fay, gil, hal):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    move_record(store, "agent", hal, "on_leave")
    team = seeder.seed("team", name="Foxtrot", max_size=8, location="Leeds")
    team2 = seeder.seed("team", name="Golf", max_size=5, location="York")
    for entry in (team, team2):
        move_record(store, "team", entry, "active")
    for team_entry, agent, role, joined in (
        (team, fay, "team_lead", "2025-01-06"),
        (team, gil, "senior", "2025-02-03"),
        (team2, hal, "agent", "2025-03-03"),
    ):
        seeder.seed(
            "team_member", team=team_entry["id"], agent=agent["id"], role=role, joined_on=joined
        )
    skill = seeder.seed("skill", name="Fraud", category="risk", certification_required=True)
    move_record(store, "skill", skill, "active")
    for agent, level, certified, expires in (
        (fay, 5, "2024-06-01", "2027-06-01"),
        (gil, 3, "2025-01-15", "2026-01-15"),
        (hal, 2, "2025-04-01", "2025-12-31"),
    ):
        seeder.seed(
            "agent_skill",
            agent=agent["id"],
            skill=skill["id"],
            level=level,
            certified_on=certified,
            expires_on=expires,
        )
    pattern = seeder.seed(
        "shift_pattern",
        name="Night",
        start_time="22:00",
        end_time="06:00",
        break_minutes=60,
        days="mon-fri",
    )
    pattern2 = seeder.seed(
        "shift_pattern",
        name="Split",
        start_time="08:00",
        end_time="20:00",
        break_minutes=90,
        days="mon-thu",
    )
    for entry in (pattern, pattern2):
        move_record(store, "shift_pattern", entry, "active")
    queue = seeder.seed("queue", name="Foxtrot Queue", channel="voice")
    move_record(store, "queue", queue, "active")
    for agent, entry, day, statuses in (
        (fay, pattern, "2026-01-19", ("published", "worked")),
        (gil, pattern, "2026-01-20", ("published",)),
        (hal, pattern2, "2026-01-21", ("published", "worked", "absent")),
        (fay, pattern2, "2026-01-22", ()),
    ):
        roster = seeder.seed(
            "roster_entry", agent=agent["id"], pattern=entry["id"], work_date=day, queue=queue["id"]
        )
        for status in statuses:
            move_record(store, "roster_entry", roster, status)


def test_agent_employment_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_employment_review"),
        "employment agents active_agents training_agents earliest_hire ",
        ("contractor", 2, 0, 1, "2020-03-01"),
        ("full_time", 5, 5, 0, "2022-01-10"),
        ("part_time", 3, 2, 0, "2025-02-03"),
    )


def test_team_location_capacity_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "team_location_capacity_review"),
        "location teams active_teams total_capacity avg_capacity ",
        (None, 2, 1, 5, 2),
        ("Bristol", 1, 1, 4, 4),
        ("Leeds", 2, 2, 14, 7),
        ("York", 1, 1, 5, 5),
    )


def test_agent_skill_level_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "agent_skill_level_review", as_of="2026-01-15"),
        "level certifications agents active expired_by_as_of first_certified ",
        (2, 3, 3, 3, 2, "2025-04-01"),
        (3, 2, 2, 2, 1, "2024-01-01"),
        (4, 2, 2, 2, 0, "2025-02-01"),
        (5, 2, 2, 2, 0, "2024-06-01"),
    )


def test_shift_pattern_break_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "shift_pattern_break_review"),
        "days patterns active_patterns total_break_minutes avg_break_minutes ",
        ("mon-fri", 3, 3, 135, 45),
        ("mon-sat", 1, 0, 45, 45),
        ("mon-thu", 1, 1, 90, 90),
        ("sat-sun", 1, 1, 30, 30),
    )


def test_roster_status_mix_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "roster_status_mix_review"),
        "status entries agents queues first_date last_date ",
        ("absent", 2, 2, 2, "2026-01-10", "2026-01-21"),
        ("planned", 2, 2, 2, "2026-01-17", "2026-01-22"),
        ("published", 6, 5, 3, "2026-01-16", "2026-01-24"),
        ("worked", 1, 1, 1, "2026-01-19", "2026-01-19"),
    )


def test_team_role_coverage_review_variant2_exact(store, seeder):
    seed_people_variant2(seeder, store)
    expect_rows(
        report_result(store, "team_role_coverage_review"),
        "role memberships active_members teams agents first_joined ",
        ("agent", 4, 3, 4, 4, "2025-03-03"),
        ("qa", 1, 0, 1, 1, "2025-06-15"),
        ("senior", 2, 2, 2, 2, "2025-02-03"),
        ("team_lead", 3, 3, 3, 3, "2025-01-05"),
    )
