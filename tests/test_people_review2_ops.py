"""Second review depth tests for the people group: exact figures."""

from __future__ import annotations

from harness import assert_desk_registered, cli_empty_reports, expect_rows, report_result
from test_people_review_ops import seed_people_review

REPORTS = [
    "agent_employment_review",
    "team_location_capacity_review",
    "agent_skill_level_review",
    "shift_pattern_break_review",
    "roster_status_mix_review",
    "team_role_coverage_review",
]


def test_people_review2_registered(store):
    assert_desk_registered(REPORTS, [], "people")


def test_people_review2_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("agent_employment_review", ()),
            ("team_location_capacity_review", ()),
            ("agent_skill_level_review", ("--as-of", "2026-01-15")),
            ("shift_pattern_break_review", ()),
            ("roster_status_mix_review", ()),
            ("team_role_coverage_review", ()),
        ],
    )


def test_agent_employment_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "agent_employment_review"),
        "employment agents active_agents training_agents earliest_hire",
        ("contractor", 1, 0, 0, "2020-03-01"),
        ("full_time", 2, 2, 0, "2022-01-10"),
        ("part_time", 1, 1, 0, "2025-12-01"),
    )


def test_team_location_capacity_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "team_location_capacity_review"),
        "location teams active_teams total_capacity avg_capacity",
        (None, 2, 1, 5, 2),
    )


def test_agent_skill_level_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "agent_skill_level_review", as_of="2026-01-15"),
        "level certifications agents active expired_by_as_of first_certified",
        (2, 1, 1, 1, 0, None),
        (3, 1, 1, 1, 1, "2024-01-01"),
        (4, 1, 1, 1, 0, "2025-06-01"),
        (5, 1, 1, 1, 0, "2025-01-01"),
    )


def test_shift_pattern_break_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "shift_pattern_break_review"),
        "days patterns active_patterns total_break_minutes avg_break_minutes",
        ("mon-fri", 1, 1, 30, 30),
        ("mon-sat", 1, 0, 45, 45),
    )


def test_roster_status_mix_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "roster_status_mix_review"),
        "status entries agents queues first_date last_date",
        ("absent", 1, 1, 1, "2026-01-10", "2026-01-10"),
        ("planned", 1, 1, 1, "2026-01-17", "2026-01-17"),
        ("published", 2, 2, 1, "2026-01-16", "2026-01-16"),
    )


def test_team_role_coverage_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "team_role_coverage_review"),
        "role memberships active_members teams agents first_joined",
        ("agent", 1, 1, 1, 1, "2025-12-10"),
        ("qa", 1, 0, 1, 1, "2025-06-15"),
        ("senior", 1, 1, 1, 1, "2026-01-02"),
        ("team_lead", 1, 1, 1, 1, "2025-01-05"),
    )
