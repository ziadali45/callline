"""Exact-figure scenarios for people depth views."""

import callline.reports_people_views  # noqa: F401
from harness import assert_reports_empty_quiet, report_result, row_tuples, walk_record

REPORT_NAMES = [
    "agent_employment_site_mix",
    "team_site_load_view",
    "team_member_role_mix",
    "agent_skill_level_load",
    "pattern_break_mix_view",
    "roster_queue_load",
    "agent_skill_depth_view",
    "team_roster_depth",
]


def test_empty_quiet(store):
    assert_reports_empty_quiet(store, REPORT_NAMES, "2026-02-15")


def test_reports_exact(store, seeder):
    site = seeder.seed("site", name="North")
    maya = seeder.seed(
        "agent", name="Maya", email="maya@example.test", employee_no="Maya", site=site["id"]
    )
    queue = seeder.seed("queue", name="People Q")
    team = seeder.seed("team", name="Alpha", queue=queue["id"], max_size=10, location="North")
    walk_record(store, "team", team, "active")
    seeder.seed("team_member", team=team["id"], agent=maya["id"], role="agent")
    skill = seeder.seed("skill", name="Billing", category="product")
    walk_record(store, "skill", skill, "active")
    seeder.seed("agent_skill", agent=maya["id"], skill=skill["id"], level=4)
    pattern = seeder.seed("shift_pattern", name="Early", break_minutes=30)
    walk_record(store, "shift_pattern", pattern, "active")
    entry = seeder.seed(
        "roster_entry",
        agent=maya["id"],
        pattern=pattern["id"],
        queue=queue["id"],
        work_date="2026-04-06",
    )
    walk_record(store, "roster_entry", entry, "published")
    assert report_result(store, "agent_employment_site_mix")["rows"][0]["agents"] == 1
    assert report_result(store, "team_site_load_view")["rows"][0]["teams"] == 1
    assert report_result(store, "team_member_role_mix")["rows"][0]["members"] == 1
    assert report_result(store, "agent_skill_level_load")["rows"][0]["level"] == 4
    assert report_result(store, "pattern_break_mix_view")["rows"][0]["patterns"] == 1
    assert report_result(store, "roster_queue_load")["rows"][0]["published"] == 1
    assert row_tuples(
        report_result(store, "agent_skill_depth_view"), "agent skills total_level max_level active"
    ) == [("Maya", 1, 4, 4, 1)]
    assert row_tuples(
        report_result(store, "team_roster_depth"), "team max_size active_members roster_entries"
    ) == [("Alpha", 10, 1, 1)]
