"""Variant scenario exact tests for the people group."""

from __future__ import annotations

from harness import expect_rows, move_record, report_result
from test_people_review_ops import seed_people_review


def seed_people_variant(seeder, store):
    seed_people_review(seeder, store)

    cara = seeder.seed(
        "agent",
        name="Cara",
        email="cara@example.test",
        employee_no="E-CARA",
        hired_on="2024-03-04",
        languages="en,es",
        employment="full_time",
    )
    dan = seeder.seed(
        "agent",
        name="Dan",
        email="dan@example.test",
        employee_no="E-DAN",
        hired_on="2025-06-02",
        languages="en",
        employment="part_time",
    )
    eve = seeder.seed(
        "agent",
        name="Eve",
        email="eve@example.test",
        employee_no="E-EVE",
        hired_on="2025-11-03",
        languages="en,fr",
        employment="contractor",
    )
    for agent in (cara, dan):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    move_record(store, "agent", eve, "training")
    team = seeder.seed("team", name="Delta", max_size=6, location="Leeds")
    team2 = seeder.seed("team", name="Echo", max_size=4, location="Bristol")
    for entry in (team, team2):
        move_record(store, "team", entry, "active")
    seeder.seed(
        "team_member", team=team["id"], agent=cara["id"], role="team_lead", joined_on="2025-01-06"
    )
    seeder.seed(
        "team_member", team=team["id"], agent=dan["id"], role="agent", joined_on="2025-06-09"
    )
    member = seeder.seed(
        "team_member", team=team2["id"], agent=eve["id"], role="agent", joined_on="2025-11-10"
    )
    move_record(store, "team_member", member, "left")
    skill = seeder.seed("skill", name="Payments", category="product", certification_required=True)
    move_record(store, "skill", skill, "active")
    seeder.seed(
        "agent_skill",
        agent=cara["id"],
        skill=skill["id"],
        level=4,
        certified_on="2025-02-01",
        expires_on="2027-02-01",
    )
    seeder.seed(
        "agent_skill",
        agent=dan["id"],
        skill=skill["id"],
        level=2,
        certified_on="2025-07-01",
        expires_on="2026-01-01",
    )
    pattern = seeder.seed(
        "shift_pattern",
        name="Evening",
        start_time="14:00",
        end_time="22:00",
        break_minutes=45,
        days="mon-fri",
    )
    pattern2 = seeder.seed(
        "shift_pattern",
        name="Weekend Cover",
        start_time="09:00",
        end_time="17:00",
        break_minutes=30,
        days="sat-sun",
    )
    for entry in (pattern, pattern2):
        move_record(store, "shift_pattern", entry, "active")
    queue = seeder.seed("queue", name="Delta Queue", channel="voice")
    move_record(store, "queue", queue, "active")
    for agent, entry, day in (
        (cara, pattern, "2026-01-19"),
        (dan, pattern, "2026-01-19"),
        (cara, pattern2, "2026-01-24"),
    ):
        roster = seeder.seed(
            "roster_entry", agent=agent["id"], pattern=entry["id"], work_date=day, queue=queue["id"]
        )
        move_record(store, "roster_entry", roster, "published")


def test_agent_employment_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "agent_employment_review"),
        "employment agents active_agents training_agents earliest_hire ",
        ("contractor", 2, 0, 1, "2020-03-01"),
        ("full_time", 3, 3, 0, "2022-01-10"),
        ("part_time", 2, 2, 0, "2025-06-02"),
    )


def test_team_location_capacity_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "team_location_capacity_review"),
        "location teams active_teams total_capacity avg_capacity ",
        (None, 2, 1, 5, 2),
        ("Bristol", 1, 1, 4, 4),
        ("Leeds", 1, 1, 6, 6),
    )


def test_agent_skill_level_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "agent_skill_level_review", as_of="2026-01-15"),
        "level certifications agents active expired_by_as_of first_certified ",
        (2, 2, 2, 2, 1, "2025-07-01"),
        (3, 1, 1, 1, 1, "2024-01-01"),
        (4, 2, 2, 2, 0, "2025-02-01"),
        (5, 1, 1, 1, 0, "2025-01-01"),
    )


def test_shift_pattern_break_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "shift_pattern_break_review"),
        "days patterns active_patterns total_break_minutes avg_break_minutes ",
        ("mon-fri", 2, 2, 75, 37),
        ("mon-sat", 1, 0, 45, 45),
        ("sat-sun", 1, 1, 30, 30),
    )


def test_roster_status_mix_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "roster_status_mix_review"),
        "status entries agents queues first_date last_date ",
        ("absent", 1, 1, 1, "2026-01-10", "2026-01-10"),
        ("planned", 1, 1, 1, "2026-01-17", "2026-01-17"),
        ("published", 5, 4, 2, "2026-01-16", "2026-01-24"),
    )


def test_team_role_coverage_review_variant_exact(store, seeder):
    seed_people_variant(seeder, store)
    expect_rows(
        report_result(store, "team_role_coverage_review"),
        "role memberships active_members teams agents first_joined ",
        ("agent", 3, 2, 3, 3, "2025-06-09"),
        ("qa", 1, 0, 1, 1, "2025-06-15"),
        ("senior", 1, 1, 1, 1, "2026-01-02"),
        ("team_lead", 2, 2, 2, 2, "2025-01-05"),
    )
