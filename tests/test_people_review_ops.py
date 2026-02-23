"""Review depth tests for the people group: exact cross-entity figures."""

from __future__ import annotations

from harness import (
    assert_desk_registered,
    cli_empty_reports,
    expect_rows,
    move_record,
    report_result,
)

REPORTS = [
    "team_capacity_review",
    "agent_skill_currency_review",
    "roster_cover_review",
    "agent_tenure_band_review",
    "shift_pattern_load_review",
    "team_role_mix_review",
    "agent_language_coverage_review",
    "roster_agent_load_review",
]


def test_people_review_registered(store):
    assert_desk_registered(REPORTS, [], "people")


def test_people_review_cli_leaves(db_path, capsys):
    cli_empty_reports(
        db_path,
        capsys,
        [
            ("team_capacity_review", ()),
            ("agent_skill_currency_review", ("--as-of", "2026-01-15")),
            ("roster_cover_review", ("--as-of", "2026-01-15")),
            ("agent_tenure_band_review", ("--as-of", "2026-01-15")),
            ("shift_pattern_load_review", ()),
            ("team_role_mix_review", ()),
            ("agent_language_coverage_review", ()),
            ("roster_agent_load_review", ("--as-of", "2026-01-15")),
        ],
    )


def seed_people_review(seeder, store):

    site = seeder.seed("site", name="North", capacity_seats=50)
    queue = seeder.seed("queue", name="Support", channel="voice")
    ann = seeder.seed(
        "agent",
        name="Ann",
        email="ann@example.test",
        employee_no="E-ANN",
        hired_on="2022-01-10",
        site=site["id"],
        languages="english spanish",
        employment="full_time",
    )
    bob = seeder.seed(
        "agent",
        name="Bob",
        email="bob@example.test",
        employee_no="E-BOB",
        hired_on="2025-12-01",
        languages="english french",
        employment="part_time",
    )
    cid = seeder.seed(
        "agent",
        name="Cid",
        email="cid@example.test",
        employee_no="E-CID",
        hired_on="2025-06-01",
        site=site["id"],
        languages="english arabic spanish",
        employment="full_time",
    )
    dee = seeder.seed(
        "agent",
        name="Dee",
        email="dee@example.test",
        employee_no="E-DEE",
        hired_on="2020-03-01",
        languages="english",
        employment="contractor",
    )
    for agent in (ann, bob, cid):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    move_record(store, "agent", dee, "exited")
    alpha = seeder.seed("team", name="Alpha", queue=queue["id"], max_size=3)
    beta = seeder.seed("team", name="Beta", max_size=2)
    move_record(store, "team", alpha, "active")
    seeder.seed(
        "team_member", team=alpha["id"], agent=ann["id"], role="team_lead", joined_on="2025-01-05"
    )
    seeder.seed(
        "team_member", team=alpha["id"], agent=bob["id"], role="agent", joined_on="2025-12-10"
    )
    gone = seeder.seed(
        "team_member", team=alpha["id"], agent=cid["id"], role="qa", joined_on="2025-06-15"
    )
    move_record(store, "team_member", gone, "left")
    seeder.seed(
        "team_member", team=beta["id"], agent=cid["id"], role="senior", joined_on="2026-01-02"
    )
    english = seeder.seed("skill", name="English", category="language")
    billing = seeder.seed("skill", name="Billing", category="product")
    seeder.seed(
        "agent_skill",
        agent=ann["id"],
        skill=english["id"],
        level=5,
        certified_on="2025-01-01",
        expires_on="2026-02-01",
    )
    seeder.seed(
        "agent_skill",
        agent=ann["id"],
        skill=billing["id"],
        level=3,
        certified_on="2024-01-01",
        expires_on="2025-12-31",
    )
    seeder.seed("agent_skill", agent=bob["id"], skill=english["id"], level=2)
    seeder.seed(
        "agent_skill",
        agent=cid["id"],
        skill=billing["id"],
        level=4,
        certified_on="2025-06-01",
        expires_on="2027-06-01",
    )
    early = seeder.seed(
        "shift_pattern",
        name="Early",
        start_time="06:00",
        end_time="14:00",
        break_minutes=30,
        days="mon-fri",
    )
    late = seeder.seed(
        "shift_pattern",
        name="Late",
        start_time="14:00",
        end_time="22:00",
        break_minutes=45,
        days="mon-sat",
    )
    move_record(store, "shift_pattern", early, "active")
    r1 = seeder.seed(
        "roster_entry",
        agent=ann["id"],
        pattern=early["id"],
        work_date="2026-01-16",
        queue=queue["id"],
    )
    r2 = seeder.seed(
        "roster_entry",
        agent=bob["id"],
        pattern=early["id"],
        work_date="2026-01-16",
        queue=queue["id"],
    )
    seeder.seed(
        "roster_entry",
        agent=ann["id"],
        pattern=late["id"],
        work_date="2026-01-17",
        queue=queue["id"],
    )
    past = seeder.seed(
        "roster_entry",
        agent=cid["id"],
        pattern=late["id"],
        work_date="2026-01-10",
        queue=queue["id"],
    )
    move_record(store, "roster_entry", r1, "published")
    move_record(store, "roster_entry", r2, "published")
    move_record(store, "roster_entry", past, "published")
    move_record(store, "roster_entry", past, "worked")
    move_record(store, "roster_entry", past, "absent")


def test_team_capacity_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "team_capacity_review"),
        "team name status max_size active_members open_seats leads departed ",
        ("TEA-0001", "Alpha", "active", 3, 2, 1, 1, 1),
        ("TEA-0002", "Beta", "forming", 2, 1, 1, 0, 0),
    )


def test_agent_skill_currency_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "agent_skill_currency_review", as_of="2026-01-15"),
        "agent name status active_skills lapsed_active expiring_30d highest_level ",
        ("AGT-0001", "Ann", "active", 2, 1, 1, 5),
        ("AGT-0002", "Bob", "active", 1, 0, 0, 2),
        ("AGT-0003", "Cid", "active", 1, 0, 0, 4),
        ("AGT-0004", "Dee", "exited", 0, 0, 0, 0),
    )


def test_roster_cover_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "roster_cover_review", as_of="2026-01-15"),
        "work_date queue entries published planned absent agents patterns ",
        ("2026-01-16", "QUE-0001", 2, 2, 0, 0, 2, 1),
        ("2026-01-17", "QUE-0001", 1, 0, 1, 0, 1, 1),
    )


def test_agent_tenure_band_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "agent_tenure_band_review", as_of="2026-01-15"),
        "band agents active_agents full_time earliest_hire ",
        ("3y_plus", 1, 1, 1, "2022-01-10"),
        ("90d_1y", 1, 1, 1, "2025-06-01"),
        ("under_90d", 1, 1, 0, "2025-12-01"),
    )


def test_shift_pattern_load_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "shift_pattern_load_review"),
        "pattern name status break_minutes entries agents worked absent ",
        ("SHP-0001", "Early", "active", 30, 2, 2, 0, 0),
        ("SHP-0002", "Late", "draft", 45, 2, 2, 0, 1),
    )


def test_team_role_mix_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "team_role_mix_review"),
        "team role members earliest_join latest_join ",
        ("TEA-0001", "agent", 1, "2025-12-10", "2025-12-10"),
        ("TEA-0001", "team_lead", 1, "2025-01-05", "2025-01-05"),
        ("TEA-0002", "senior", 1, "2026-01-02", "2026-01-02"),
    )


def test_agent_language_coverage_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "agent_language_coverage_review"),
        "employment agents active_agents spanish french arabic without_site ",
        ("full_time", 2, 2, 2, 0, 1, 0),
        ("part_time", 1, 1, 0, 1, 0, 1),
    )


def test_roster_agent_load_review_exact(store, seeder):
    seed_people_review(seeder, store)
    expect_rows(
        report_result(store, "roster_agent_load_review", as_of="2026-01-15"),
        "agent name upcoming_entries upcoming_days next_shift absences ",
        ("AGT-0001", "Ann", 2, 2, "2026-01-16", 0),
        ("AGT-0002", "Bob", 1, 1, "2026-01-16", 0),
        ("AGT-0003", "Cid", 0, 0, None, 1),
    )
