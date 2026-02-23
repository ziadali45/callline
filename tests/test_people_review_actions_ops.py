"""People review action tests: exact results and stable refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_people(store, seeder):
    ann = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    bob = seeder.seed("agent", name="Bob", email="bob@example.test", employee_no="E-BOB")
    for agent in (ann, bob):
        move_record(store, "agent", agent, "training")
        move_record(store, "agent", agent, "active")
    team = seeder.seed("team", name="Alpha", max_size=3)
    move_record(store, "team", team, "active")
    member = seeder.seed(
        "team_member", team=team["id"], agent=ann["id"], role="agent", joined_on="2025-01-05"
    )
    pattern = seeder.seed(
        "shift_pattern",
        name="Early",
        start_time="06:00",
        end_time="14:00",
        break_minutes=30,
        days="mon-fri",
    )
    seeder.seed("roster_entry", agent=bob["id"], pattern=pattern["id"], work_date="2026-01-20")
    return ann, bob, team, member


def test_exit_agent_review_guard_refusals(store, seeder):
    ann, bob, _team, _member = seed_people(store, seeder)
    refuse_action(
        store,
        "agent_team_active",
        "exit_agent_review_guard",
        agent=ann["code"],
        as_of="2026-01-15",
        reason="resignation confirmed today",
    )
    refuse_action(
        store,
        "agent_roster_upcoming",
        "exit_agent_review_guard",
        agent=bob["code"],
        as_of="2026-01-15",
        reason="resignation confirmed today",
    )
    refuse_action(
        store,
        "agent_exit_reason_short",
        "exit_agent_review_guard",
        agent=ann["code"],
        as_of="2026-01-15",
        reason="left",
    )


def test_exit_agent_and_disband_team_review(store, seeder):
    ann, _bob, team, member = seed_people(store, seeder)
    refuse_action(
        store,
        "team_members_active",
        "disband_team_review_guard",
        team=team["code"],
        reason="team merged into support",
    )
    move_record(store, "team_member", member, "left")
    result = act(
        store,
        "exit_agent_review_guard",
        agent=ann["code"],
        as_of="2026-01-15",
        reason="resignation confirmed today",
    )
    exact(result, agent=ann["code"], status="exited", upcoming_roster=0)
    assert status_of(store, "agent", ann["code"]) == "exited"
    result = act(
        store,
        "disband_team_review_guard",
        team=team["code"],
        reason="team merged into support",
    )
    exact(result, team=team["code"], status="disbanded", departed_members=1)
    refuse_action(
        store,
        "team_not_active",
        "disband_team_review_guard",
        team=team["code"],
        reason="team merged into support",
    )
