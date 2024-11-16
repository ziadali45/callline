"""Seeded exact-figure scenarios for people and queues operations.

Two shared scenarios assert every people/queues report as whole ordered
row lists (counts, averages, alert totals); actions are asserted by
exact result payloads and the records they leave behind, refusals by
stable error code with stored records proven unchanged.
"""

import json
import shlex

import pytest

from callline import records
from callline.actions import run_action
from callline.reports_engine import run_report
from harness import ACTOR, refuse_action, refused, run_json

ACTIVE = ("training", "active")


def walk(seeder, entity, code, *targets):
    record = None
    for target in targets:
        record = records.transition_record(seeder.store, entity, code, target, ACTOR)
        assert record["status"] == target
    return record


def get(seeder, entity, code):
    return records.get_record(seeder.store, entity, code)


def status(seeder, entity, code):
    return get(seeder, entity, code)["status"]


def update(seeder, entity, code, values):
    return records.update_record(seeder.store, entity, code, values, ACTOR)


def act(seeder, name, **params):
    return run_action(seeder.store, name, params, ACTOR)["result"]


def tuples(result, *columns):
    """Exact rows as tuples, with the column names themselves asserted."""
    assert result["row_count"] == len(result["rows"])
    for row in result["rows"]:
        assert list(row) == list(columns)
    return [tuple(row[column] for column in columns) for row in result["rows"]]


def rows(seeder, name, *columns, **params):
    result = run_report(seeder.store, name, params)
    assert result["report"] == name
    return tuples(result, *columns)


def mk(seeder, entity, path=(), **over):
    record = seeder.seed(entity, **over)
    if path:
        walk(seeder, entity, record["code"], *path)
    return get(seeder, entity, record["code"])


def certify(seeder, who, what, level, certified_on="2026-01-10", expires_on=None):
    values = {"agent": who["id"], "skill": what["id"], "level": level, "certified_on": certified_on}
    if expires_on is not None:
        values["expires_on"] = expires_on
    return seeder.seed("agent_skill", **values)


def test_people_reports_exact(seeder):
    seed = seeder.seed
    people = {}
    for key, employment, path in [
        ("ann", "full_time", ACTIVE),
        ("bob", "full_time", ACTIVE),
        ("cid", "part_time", ACTIVE),
        ("gus", "full_time", ACTIVE),
        ("dee", "part_time", ("training",)),
        ("eve", "full_time", ()),
        ("fay", "contractor", (*ACTIVE, "on_leave")),
    ]:
        people[key] = mk(seeder, "agent", path, name=f"PQ {key.title()}", employment=employment)
    teams = {
        name: mk(seeder, "team", name=f"PQ {name}", max_size=size)
        for name, size in [("Alpha", 3), ("Beta", 5), ("Empty", 2)]
    }
    for team, who in [("Alpha", "ann"), ("Alpha", "bob"), ("Beta", "cid")]:
        seed("team_member", team=teams[team]["id"], agent=people[who]["id"])
    stale = seed("team_member", team=teams["Alpha"]["id"], agent=people["fay"]["id"])
    walk(seeder, "team_member", stale["code"], "left")
    skills = {}
    for name, path in [
        ("Billing", ("active",)),
        ("Tech", ("active",)),
        ("Language", ("active",)),
        ("Unused", ()),
    ]:
        skills[name] = mk(seeder, "skill", path, name=f"PQ {name}", category="PQ")
    for who, what, level, expires in [
        ("ann", "Billing", 5, "2026-03-01"),
        ("ann", "Tech", 4, None),
        ("ann", "Language", 2, None),
        ("bob", "Billing", 3, None),
        ("bob", "Tech", 2, "2026-01-20"),
        ("cid", "Tech", 3, "2026-09-09"),
        ("gus", "Billing", 1, "2026-01-05"),
    ]:
        certified = "2025-12-01" if who == "gus" else "2026-01-10"
        held = certify(seeder, people[who], skills[what], level, certified, expires)
        if who == "gus":
            walk(seeder, "agent_skill", held["code"], "revoked")
    patterns = {
        name: seed("shift_pattern", name=f"PQ {name}")
        for name in ("Early", "Late", "Unused Pattern")
    }
    queues = {name: mk(seeder, "queue", name=f"PQ {name}") for name in ("Roster One", "Roster Two")}
    for who, pattern, on_queue, work_date, path in [
        ("ann", "Early", "Roster One", "2026-02-02", ()),
        ("bob", "Early", "Roster One", "2026-02-03", ()),
        ("cid", "Late", "Roster One", "2026-02-02", ("published",)),
        ("gus", "Late", "Roster Two", "2026-02-02", ("published", "worked")),
        ("dee", "Early", None, "2026-02-04", ()),
    ]:
        values = dict(agent=people[who]["id"], pattern=patterns[pattern]["id"], work_date=work_date)
        if on_queue is not None:
            values["queue"] = queues[on_queue]["id"]
        entry = seed("roster_entry", **values)
        if path:
            walk(seeder, "roster_entry", entry["code"], *path)
    assert rows(seeder, "agents_by_status", "status", "agents") == [
        ("active", 4),
        ("applicant", 1),
        ("on_leave", 1),
        ("training", 1),
    ]
    # Employment counts active only: part-time trainee/on-leave excluded.
    assert rows(seeder, "agents_by_employment", "employment", "agents") == [
        ("full_time", 3),
        ("part_time", 1),
    ]
    result = run_report(seeder.store, "team_capacity_headroom_by_team", {})
    assert [(r["team"], r["max_size"], r["members"], r["headroom"]) for r in result["rows"]] == [
        ("PQ Alpha", 3, 2, 1),
        ("PQ Beta", 5, 1, 4),
        ("PQ Empty", 2, 0, 2),
    ]
    assert result["alerts"] == 0
    # Gus never joined; Fay's left membership and Dee's training exclude them.
    assert rows(seeder, "agents_without_team", "code", "name") == [
        (people["gus"]["code"], "PQ Gus")
    ]
    depth = run_report(seeder.store, "skill_depth_by_skill", {"as_of": "2026-01-15"})
    assert [(r["skill"], r["certified"], r["avg_level_x100"]) for r in depth["rows"]] == [
        ("PQ Language", 1, 200),
        ("PQ Unused", 0, 0),
        ("PQ Tech", 3, 300),
        ("PQ Billing", 2, 400),
    ]
    agents = run_report(seeder.store, "agent_skill_depth_by_agent", {"as_of": "2026-01-15"})
    assert [(r["agent"], r["skills"], r["max_level"]) for r in agents["rows"]] == [
        ("PQ Bob", 2, 3),
        ("PQ Ann", 3, 5),
        ("PQ Cid", 1, 3),
        ("PQ Gus", 0, 0),
    ]
    # Boundary date included; later expiry and the revoked skill excluded.
    assert rows(seeder, "skills_expiring", "agent", "skill", "expires_on", until="2026-03-01") == [
        ("PQ Bob", "PQ Tech", "2026-01-20"),
        ("PQ Ann", "PQ Billing", "2026-03-01"),
    ]
    assert rows(seeder, "skills_expiring", "agent", "skill", "expires_on", until="2026-01-19") == []
    assert rows(seeder, "roster_by_queue", "queue", "status", "entries") == [
        ("PQ Roster One", "planned", 2),
        ("PQ Roster One", "published", 1),
        ("PQ Roster Two", "worked", 1),
    ]
    assert rows(seeder, "shift_patterns_in_use", "pattern", "roster_entries") == [
        ("PQ Early", 3),
        ("PQ Late", 2),
        ("PQ Unused Pattern", 0),
    ]


def test_queues_reports_exact(seeder):
    seed = seeder.seed
    hub = mk(seeder, "queue", ("active",), name="PQ Hub", channel="voice", priority=1)
    mk(
        seeder,
        "queue",
        ("active",),
        name="PQ Voice Overflow",
        channel="voice",
        priority=3,
        overflow_queue=hub["id"],
    )
    chat = mk(
        seeder,
        "queue",
        ("active",),
        name="PQ Chat Desk",
        channel="chat",
        priority=1,
        overflow_queue=hub["id"],
    )
    email = mk(
        seeder,
        "queue",
        name="PQ Email Planned",
        channel="email",
        priority=2,
        overflow_queue=chat["id"],
    )
    social = mk(
        seeder, "queue", ("active", "paused"), name="PQ Social Paused", channel="social", priority=9
    )
    for q, name, within, pct, hours, path in [
        (hub, "PQ Hub SLA", 20, 90, 4, ("active",)),
        (chat, "PQ Chat SLA", 60, 80, 24, ("active",)),
        (email, "PQ Draft SLA", 5, 99, 1, ()),
        (social, "PQ Old SLA", 90, 70, 48, ("active", "superseded")),
    ]:
        mk(
            seeder,
            "sla_policy",
            path,
            queue=q["id"],
            name=name,
            answer_pct=pct,
            answer_within_seconds=within,
            resolution_hours=hours,
        )
    for q, answered_values in [(hub, (80, 85, 70, 89, 95)), (chat, (79, 80, 100))]:
        for answered in answered_values:
            seed(
                "service_snapshot",
                queue=q["id"],
                offered=100,
                answered=answered,
                abandoned=100 - answered,
            )
    seed("service_snapshot", queue=hub["id"], offered=0, answered=0, abandoned=0)
    dispositions = {}
    for name, category, sale, path in [
        ("Sold", "PQ sales", True, ()),
        ("Upsell", "PQ sales", True, ()),
        ("Callback", "PQ service", False, ()),
        ("Old Code", "PQ service", True, ("retired",)),
    ]:
        dispositions[name] = mk(
            seeder, "disposition", path, name=f"PQ {name}", category=category, counts_as_sale=sale
        )
    for name, calls in [("Sold", 3), ("Callback", 2), ("Upsell", 1)]:
        for _ in range(calls):
            seed("call", queue=hub["id"], disposition=dispositions[name]["id"])
    seed("call", queue=hub["id"])  # undispositioned call counts nowhere
    for name, category, seconds, path in [
        ("Billing Short", "PQ billing", 60, ()),
        ("Billing Long", "PQ billing", 180, ()),
        ("Tech Wrap", "PQ tech", 45, ()),
        ("Billing Retired", "PQ billing", 999, ("retired",)),
        ("Legacy Wrap", "PQ legacy", 30, ("retired",)),
    ]:
        mk(seeder, "wrapup_code", path, name=f"PQ {name}", category=category, max_seconds=seconds)
    assert rows(seeder, "queues_by_channel", "channel", "queues") == [("chat", 1), ("voice", 2)]
    assert rows(seeder, "queue_priority_load", "priority", "queues") == [(1, 2), (3, 1)]
    # Overflow depth: the planned queue chains through chat to the hub.
    overflow = run_report(seeder.store, "overflow_depth_by_queue", {})
    assert [(r["queue"], r["overflow_to"], r["chain_depth"]) for r in overflow["rows"]] == [
        ("PQ Email Planned", "PQ Chat Desk", 2),
        ("PQ Chat Desk", "PQ Hub", 1),
        ("PQ Voice Overflow", "PQ Hub", 1),
    ]
    assert rows(
        seeder, "sla_targets", "queue", "answer_within_seconds", "answer_pct", "resolution_hours"
    ) == [("PQ Hub", 20, 90, 4), ("PQ Chat Desk", 60, 80, 24)]
    result = run_report(seeder.store, "sla_breaches_by_queue", {})
    assert tuples(result, "queue", "snapshots") == [("PQ Hub", 4), ("PQ Chat Desk", 1)]
    assert result["alerts"] == 1  # only the queue above three breaches alerts
    assert rows(seeder, "disposition_mix", "disposition", "calls") == [
        ("PQ Sold", 3),
        ("PQ Callback", 2),
        ("PQ Upsell", 1),
        ("PQ Old Code", 0),
    ]
    outcomes = run_report(seeder.store, "disposition_outcome_by_category", {})
    assert [
        (r["category"], r["dispositions"], r["sale_dispositions"], r["calls"])
        for r in outcomes["rows"]
    ] == [("PQ sales", 2, 2, 4), ("PQ service", 2, 1, 2)]
    span = run_report(seeder.store, "wrapup_code_span_by_category", {})
    assert [
        (r["category"], r["active_codes"], r["max_max_seconds"]) for r in span["rows"]
    ] == [("PQ billing", 2, 999), ("PQ legacy", 0, 30), ("PQ tech", 1, 45)]


def test_queue_skill_coverage_and_certification_exact(seeder):
    covered = mk(seeder, "queue", ("active",), name="PQ Covered")
    mk(seeder, "queue", ("active",), name="PQ Bare")
    skills = {}
    for name, category, cert, path in [
        ("Certified", "PQ compliance", True, ("active",)),
        ("Plain", "PQ general", False, ("active",)),
        ("Third", "PQ general", False, ("active",)),
        ("Draft Certified", "PQ compliance", True, ()),
        ("Retired Certified", "PQ compliance", True, ("active", "retired")),
    ]:
        skills[name] = mk(
            seeder, "skill", path, name=f"PQ {name}", category=category, certification_required=cert
        )
    for name, level, weight in [("Certified", 2, 40), ("Plain", 4, 60), ("Third", 5, 10)]:
        link = seeder.seed(
            "queue_skill",
            queue=covered["id"],
            skill=skills[name]["id"],
            minimum_level=level,
            weight=weight,
        )
        if name == "Third":
            walk(seeder, "queue_skill", link["code"], "retired")
    gap = run_report(seeder.store, "queue_skill_gap_by_queue", {})
    assert [
        (r["queue"], r["skills_required"], r["avg_min_level_x10"], r["uncovered_skills"])
        for r in gap["rows"]
    ] == [("PQ Covered", 2, 30, 2), ("PQ Bare", 0, 0, 0)]
    assert rows(seeder, "skills_requiring_certification", "name", "category") == [
        ("PQ Certified", "PQ compliance")
    ]


def test_people_queue_actions_happy_paths(seeder):
    seed = seeder.seed
    who = mk(seeder, "agent", ("training",), name="PQ Action Agent")
    assert act(seeder, "activate_agent", agent=who["code"]) == {"agent": who["code"]}
    walk(seeder, "agent", who["code"], "on_leave")
    assert act(seeder, "activate_agent", agent=who["code"]) == {"agent": who["code"]}
    assert status(seeder, "agent", who["code"]) == "active"
    q = mk(seeder, "queue", name="PQ Action Queue")
    assert act(seeder, "activate_queue", queue=q["code"]) == {"queue": q["code"]}
    walk(seeder, "queue", q["code"], "paused")
    assert act(seeder, "activate_queue", queue=q["code"]) == {"queue": q["code"]}
    teams = [
        mk(seeder, "team", name=name, max_size=4)
        for name in ("PQ Move From One", "PQ Move From Two", "PQ Move Target")
    ]
    old = [
        seed("team_member", team=team["id"], agent=who["id"], role="senior") for team in teams[:2]
    ]
    result = act(
        seeder, "move_agent_team", agent=who["id"], team=teams[2]["id"], joined_on="2026-04-01"
    )
    assert result["left"] == 2
    member = get(seeder, "team_member", result["member"])
    assert (member["team"], member["agent"], member["role"], member["joined_on"]) == (
        teams[2]["id"],
        who["id"],
        "agent",
        "2026-04-01",
    )
    assert [status(seeder, "team_member", row["code"]) for row in old] == ["left", "left"]
    what = mk(
        seeder,
        "skill",
        ("active",),
        name="PQ Action Skill",
        category="PQ",
        certification_required=True,
    )

    def certify_at(level, certified_on):
        return act(
            seeder,
            "certify_skill",
            agent=who["id"],
            skill=what["id"],
            level=level,
            certified_on=certified_on,
        )

    result = certify_at(3, "2026-02-01")
    assert result["level"] == 3
    assert certify_at(5, "2026-05-01") == {"agent_skill": result["agent_skill"], "level": 5}
    updated = get(seeder, "agent_skill", result["agent_skill"])
    assert (updated["agent"], updated["skill"], updated["level"], updated["certified_on"]) == (
        who["id"],
        what["id"],
        5,
        "2026-05-01",
    )
    result = act(
        seeder, "record_absence", agent=who["code"], absence_date="2026-03-17", kind="sick"
    )
    assert result["kind"] == "sick"
    absence = get(seeder, "absence", result["absence"])
    assert absence["status"] == "verified"
    assert (absence["agent"], absence["absence_date"]) == (who["id"], "2026-03-17")


def test_people_queue_action_refusals_roll_back(seeder):
    seed = seeder.seed
    who = mk(seeder, "agent", ACTIVE, name="PQ Blocked Agent")
    refuse_action(
        seeder.store,
        "bad_transition",
        "activate_agent",
        agent=who["code"],
    )
    applicant = mk(seeder, "agent", name="PQ Blocked Applicant")
    refuse_action(
        seeder.store,
        "bad_transition",
        "activate_agent",
        agent=applicant["code"],
    )
    assert status(seeder, "agent", applicant["code"]) == "applicant"
    refuse_action(
        seeder.store,
        "not_found",
        "activate_agent",
        agent="AGT-9999",
    )
    retired = mk(seeder, "queue", ("active", "paused", "retired"), name="PQ Retired Queue")
    refuse_action(
        seeder.store,
        "bad_transition",
        "activate_queue",
        queue=retired["code"],
    )
    home = mk(seeder, "team", name="PQ Home Team", max_size=4)
    home_member = seed("team_member", team=home["id"], agent=who["id"])
    peer = mk(seeder, "agent", ACTIVE, name="PQ Home Peer")
    seed("team_member", team=home["id"], agent=peer["id"])
    full = mk(seeder, "team", name="PQ Full Team", max_size=1)
    occupant = mk(seeder, "agent", ACTIVE, name="PQ Occupant")
    seed("team_member", team=full["id"], agent=occupant["id"])

    def move_to(team, joined_on):
        return act(seeder, "move_agent_team", agent=who["id"], team=team["id"], joined_on=joined_on)

    refused("team_capacity", move_to, full, "2026-04-02")
    # The failed move must not strand the agent outside the home team.
    assert status(seeder, "team_member", home_member["code"]) == "active"
    teams = run_report(seeder.store, "team_capacity_headroom_by_team", {})
    assert [(r["team"], r["members"]) for r in teams["rows"]] == [
        ("PQ Full Team", 1),
        ("PQ Home Team", 2),
    ]
    # Rejoining the same team collides with the existing membership row.
    refused("duplicate_value", move_to, home, "2026-04-03")
    assert status(seeder, "team_member", home_member["code"]) == "active"
    what = mk(seeder, "skill", ("active",), name="PQ Blocked Skill", category="PQ")
    held = certify(seeder, who, what, 4, "2026-01-01", expires_on="2026-06-30")

    def recertify(level, certified_on, agent_id=None):
        return act(
            seeder,
            "certify_skill",
            agent=agent_id or who["id"],
            skill=what["id"],
            level=level,
            certified_on=certified_on,
        )

    for level in (0, 6):
        refused("out_of_range", recertify, level, "2026-02-01")
    refused("skill_dates", recertify, 5, "2026-07-01")
    unchanged = get(seeder, "agent_skill", held["code"])
    assert (unchanged["level"], unchanged["certified_on"]) == (4, "2026-01-01")
    walk(seeder, "agent_skill", held["code"], "revoked")
    refused("duplicate_value", recertify, 2, "2026-08-01")
    assert status(seeder, "agent_skill", held["code"]) == "revoked"
    refused("bad_reference", recertify, 2, "2026-08-01", agent_id=999998)


@pytest.mark.parametrize(
    "name,params,code",
    [
        ("activate_agent", {}, "missing_param"),
        ("activate_queue", {"queue": "QUE-0001", "bogus": 1}, "unknown_param"),
        ("move_agent_team", {"agent": 1, "team": 1}, "missing_param"),
        ("certify_skill", {"agent": 1, "skill": 1, "level": 3}, "missing_param"),
        (
            "certify_skill",
            {
                "agent": 1,
                "skill": 1,
                "level": 3,
                "certified_on": "2026-01-01",
                "expires_on": "2027-01-01",
            },
            "unknown_param",
        ),
    ],
)
def test_people_queue_action_param_refusals(seeder, name, params, code):
    refuse_action(
        seeder.store,
        code,
        name,
        **params,
    )


def test_team_capacity_and_skill_dates(seeder):
    seed = seeder.seed
    team = mk(seeder, "team", name="PQ Tiny Team", max_size=2)
    members = []
    for name in ("PQ Tiny One", "PQ Tiny Two"):
        who = mk(seeder, "agent", ACTIVE, name=name)
        members.append(seed("team_member", team=team["id"], agent=who["id"]))
    third = mk(seeder, "agent", ACTIVE, name="PQ Tiny Three")
    error = refused("team_capacity", seed, "team_member", team=team["id"], agent=third["id"])
    assert "capacity 2" in error.message
    # Editing an existing member at capacity is not a new seat.
    assert (
        update(seeder, "team_member", members[0]["code"], {"role": "team_lead"})["role"]
        == "team_lead"
    )
    walk(seeder, "team_member", members[1]["code"], "left")
    assert seed("team_member", team=team["id"], agent=third["id"])["status"] == "active"
    tiny = run_report(seeder.store, "team_capacity_headroom_by_team", {})
    assert [(r["team"], r["max_size"], r["members"]) for r in tiny["rows"]] == [
        ("PQ Tiny Team", 2, 2)
    ]
    what = mk(seeder, "skill", name="PQ Dates Skill", category="PQ")
    refused(
        "skill_dates",
        certify,
        seeder,
        third,
        what,
        3,
        certified_on="2026-05-02",
        expires_on="2026-05-01",
    )
    same_day = certify(seeder, third, what, 3, "2026-05-02", expires_on="2026-05-02")
    refused(
        "skill_dates", update, seeder, "agent_skill", same_day["code"], {"expires_on": "2026-05-01"}
    )
    refused(
        "skill_dates",
        update,
        seeder,
        "agent_skill",
        same_day["code"],
        {"certified_on": "2026-05-03"},
    )
    unchanged = get(seeder, "agent_skill", same_day["code"])
    assert (unchanged["certified_on"], unchanged["expires_on"]) == ("2026-05-02", "2026-05-02")
    other = mk(seeder, "skill", name="PQ Open Skill", category="PQ")
    assert certify(seeder, third, other, 2, "2026-05-02")["expires_on"] is None


def test_roster_overlap_and_queue_skill_rules(seeder):
    seed = seeder.seed
    who = mk(seeder, "agent", name="PQ Roster Clash")
    pattern = seed("shift_pattern", name="PQ Clash Pattern")

    def roster(agent, work_date):
        return seed("roster_entry", agent=agent["id"], pattern=pattern["id"], work_date=work_date)

    entry = roster(who, "2026-03-02")
    refused("roster_overlap", roster, who, "2026-03-02")
    other_day = roster(who, "2026-03-03")
    refused(
        "roster_overlap",
        update,
        seeder,
        "roster_entry",
        other_day["code"],
        {"work_date": "2026-03-02"},
    )
    assert get(seeder, "roster_entry", other_day["code"])["work_date"] == "2026-03-03"
    peer = mk(seeder, "agent", name="PQ Roster Peer")
    roster(peer, "2026-03-02")
    walk(seeder, "roster_entry", entry["code"], "cancelled")
    assert roster(who, "2026-03-02")["status"] == "planned"
    q = mk(seeder, "queue", name="PQ Rule Queue")
    what = mk(seeder, "skill", ("active",), name="PQ Rule Skill", category="PQ")

    def link(skill, level, weight):
        return seed(
            "queue_skill", queue=q["id"], skill=skill["id"], minimum_level=level, weight=weight
        )

    first = link(what, 3, 55)
    refused("duplicate_value", link, what, 1, 5)
    walk(seeder, "queue_skill", first["code"], "retired")
    # Retiring the link does not free the queue/skill pair for a new row.
    refused("duplicate_value", link, what, 2, 5)
    other = mk(seeder, "skill", ("active",), name="PQ Rule Skill Two", category="PQ")
    edge = link(other, 5, 100)
    refused("out_of_range", update, seeder, "queue_skill", edge["code"], {"minimum_level": 6})
    refused("out_of_range", update, seeder, "queue_skill", edge["code"], {"weight": 101})
    unchanged = get(seeder, "queue_skill", edge["code"])
    assert (unchanged["minimum_level"], unchanged["weight"]) == (5, 100)


@pytest.mark.parametrize(
    "entity,overrides,code",
    [
        ("agent", {"employment": "gig"}, "bad_choice"),
        ("agent", {"hired_on": "15/01/2026"}, "bad_date"),
        ("team", {"max_size": -1}, "out_of_range"),
        ("team_member", {"role": "boss"}, "bad_choice"),
        ("agent_skill", {"level": 0}, "out_of_range"),
        ("agent_skill", {"level": 6}, "out_of_range"),
        ("queue", {"channel": "fax"}, "bad_choice"),
        ("queue", {"priority": 0}, "out_of_range"),
        ("queue", {"priority": 10}, "out_of_range"),
        ("queue_skill", {"minimum_level": 0}, "out_of_range"),
        ("queue_skill", {"weight": 101}, "out_of_range"),
        ("sla_policy", {"answer_pct": 101}, "out_of_range"),
        ("disposition", {"counts_as_sale": "yes"}, "bad_type"),
        ("team", {"queue": 987649}, "bad_reference"),
        ("team_member", {"team": 987652}, "bad_reference"),
        ("roster_entry", {"pattern": 987651}, "bad_reference"),
        ("queue", {"overflow_queue": 987650}, "bad_reference"),
        ("queue_skill", {"queue": 987654}, "bad_reference"),
    ],
)
def test_field_and_reference_refusals(seeder, entity, overrides, code):
    refused(code, seeder.seed, entity, **overrides)


@pytest.mark.parametrize(
    "entity,field",
    [
        ("agent", "email"),
        ("agent", "employee_no"),
        ("team", "name"),
        ("skill", "name"),
        ("disposition", "name"),
        ("wrapup_code", "name"),
    ],
)
def test_unique_field_refusals(seeder, entity, field):
    first = seeder.seed(entity)
    refused("duplicate_value", seeder.seed, entity, **{field: first[field]})


def test_queue_name_unique_per_client_and_email_collision(seeder):
    first = mk(seeder, "queue", name="PQ Shared Name")
    refused("duplicate_value", seeder.seed, "queue", name="PQ Shared Name", client=first["client"])
    other_client = seeder.seed("client", name="PQ Other Client")
    twin = seeder.seed("queue", name="PQ Shared Name", client=other_client["id"])
    assert twin["client"] == other_client["id"]
    one = mk(seeder, "agent", name="PQ Email One")
    two = mk(seeder, "agent", name="PQ Email Two")
    refused("duplicate_value", update, seeder, "agent", two["code"], {"email": one["email"]})
    assert get(seeder, "agent", two["code"])["email"] == two["email"]


@pytest.mark.parametrize(
    "entity,path",
    [
        ("agent", ("training", "active", "on_leave", "active")),
        ("agent", ("exited",)),
        ("team", ("active", "disbanded")),
        ("team_member", ("left",)),
        ("agent_skill", ("expired", "revoked")),
        ("shift_pattern", ("active", "retired")),
        ("roster_entry", ("published", "worked", "absent", "cancelled")),
        ("queue", ("active", "paused", "active", "paused", "retired")),
        ("skill", ("active", "retired")),
        ("queue_skill", ("retired",)),
        ("sla_policy", ("active", "superseded")),
        ("disposition", ("retired",)),
        ("wrapup_code", ("retired",)),
    ],
)
def test_lifecycle_walks_allowed(seeder, entity, path):
    record = seeder.seed(entity)
    assert walk(seeder, entity, record["code"], *path)["status"] == path[-1]


@pytest.mark.parametrize(
    "entity,setup,target",
    [
        ("agent", (), "active"),
        ("agent", ("training",), "on_leave"),
        ("agent", ACTIVE, "exited"),
        ("agent", ("exited",), "training"),
        ("team", (), "disbanded"),
        ("team_member", ("left",), "active"),
        ("agent_skill", ("expired",), "active"),
        ("shift_pattern", (), "retired"),
        ("roster_entry", (), "worked"),
        ("roster_entry", ("published",), "absent"),
        ("queue", ("active",), "retired"),
        ("queue", ("active", "paused", "retired"), "active"),
        ("skill", (), "retired"),
        ("queue_skill", ("retired",), "active"),
        ("sla_policy", (), "superseded"),
        ("disposition", ("retired",), "active"),
        ("wrapup_code", ("retired",), "active"),
    ],
)
def test_lifecycle_jumps_refused(seeder, entity, setup, target):
    record = seeder.seed(entity)
    if setup:
        walk(seeder, entity, record["code"], *setup)
    before = status(seeder, entity, record["code"])
    refused("bad_transition", walk, seeder, entity, record["code"], target)
    assert status(seeder, entity, record["code"]) == before


@pytest.mark.parametrize("entity,target", [("agent", "bogus"), ("queue", "open")])
def test_unknown_status_refused(seeder, entity, target):
    record = seeder.seed(entity)
    refused("bad_status", walk, seeder, entity, record["code"], target)


def cli_ok(db, capsys, command):
    code, payload, err = run_json(db, capsys, *shlex.split(command))
    assert code == 0, err
    return payload


def cli_err(db, capsys, command):
    code, payload, err = run_json(db, capsys, *shlex.split(command))
    assert payload is None
    # A structured log line precedes the error document on stderr.
    return code, json.loads(err[err.index("{\n") :])["error"]


def test_cli_queue_and_agent_lifecycle(db_path, capsys):
    def run(command):
        return cli_ok(db_path, capsys, command)

    def err_of(command):
        return cli_err(db_path, capsys, command)

    client = run(
        "client add --name 'PQ CLI Client' --industry retail --country GB --credit-limit 2500.00"
    )
    assert (client["code"], client["credit_limit"]) == ("CLI-0001", 250000)
    q = run(
        "queue add --name 'PQ CLI Voice' --client CLI-0001 --channel voice "
        "--priority 2 --target-answer-seconds 25"
    )
    assert (q["code"], q["status"], q["priority"]) == ("QUE-0001", "planned", 2)
    assert err_of(
        "queue add --name 'PQ CLI Voice' --client CLI-0001 --channel chat "
        "--priority 4 --target-answer-seconds 40"
    ) == (1, "duplicate_value")
    result = run("action activate_queue --queue QUE-0001")
    assert result == {"action": "activate_queue", "result": {"queue": "QUE-0001"}}
    shown = run("queue show QUE-0001")
    assert (shown["status"], shown["channel"]) == ("active", "voice")
    listing = run("queue list --status active")
    assert listing["total"] == 1
    assert [row["code"] for row in listing["rows"]] == ["QUE-0001"]
    payload = run("report queues_by_channel")
    assert payload["rows"] == [{"channel": "voice", "queues": 1}]
    assert (payload["row_count"], payload["alerts"]) == (1, 0)
    who = run(
        "agent add --name 'PQ CLI Agent' --email pqe100@pq.example "
        "--employee-no PQE100 --hired-on 2026-01-05 --languages en "
        "--employment full_time"
    )
    assert (who["code"], who["status"]) == ("AGT-0001", "applicant")
    assert err_of("action activate_agent --agent AGT-0001") == (1, "bad_transition")
    assert run("agent transition AGT-0001 training")["status"] == "training"
    result = run("action activate_agent --agent AGT-0001")
    assert result == {"action": "activate_agent", "result": {"agent": "AGT-0001"}}
    assert run("report agents_by_status")["rows"] == [{"status": "active", "agents": 1}]
    assert run("report agents_without_team")["rows"] == [
        {"code": "AGT-0001", "name": "PQ CLI Agent"}
    ]


def test_cli_team_capacity_certify_move_and_expiring(db_path, capsys):
    def run(command):
        return cli_ok(db_path, capsys, command)

    def add_agent(name, employee_no):
        return run(
            f"agent add --name '{name}' --email {employee_no.lower()}@pq.example "
            f"--employee-no {employee_no} --hired-on 2026-01-05 --languages en "
            "--employment full_time"
        )

    team = run("team add --name 'PQ CLI Team' --max-size 1")
    assert team["code"] == "TEA-0001"
    add_agent("PQ CLI Member", "PQE200")
    add_agent("PQ CLI Second", "PQE201")
    member = run(
        "team_member add --team TEA-0001 --agent AGT-0001 --role senior --joined-on 2026-02-01"
    )
    assert (member["code"], member["role"]) == ("TMB-0001", "senior")
    assert cli_err(
        db_path,
        capsys,
        "team_member add --team TEA-0001 --agent AGT-0002 --role agent --joined-on 2026-02-02",
    ) == (1, "team_capacity")
    what = run("skill add --name 'PQ CLI Skill' --category 'PQ cli' --certification-required true")
    assert (what["code"], what["certification_required"]) == ("SKL-0001", 1)
    result = run(
        "action certify_skill --agent AGT-0001 --skill SKL-0001 --level 4 --certified-on 2026-02-03"
    )
    assert result["result"] == {"agent_skill": "ASK-0001", "level": 4}
    run("agent transition AGT-0001 training")
    run("action activate_agent --agent AGT-0001")
    depth = run("report agent_skill_depth_by_agent --as-of 2026-02-03")["rows"]
    assert [(r["agent"], r["skills"], r["max_level"]) for r in depth] == [
        ("PQ CLI Member", 1, 4)
    ]
    held = run(
        "agent_skill add --agent AGT-0002 --skill SKL-0001 --level 3 "
        "--certified-on 2026-01-01 --expires-on 2026-04-15"
    )
    assert held["code"] == "ASK-0002"
    payload = run("report skills_expiring --until 2026-04-15")
    assert payload["rows"] == [
        {"agent": "PQ CLI Second", "skill": "PQ CLI Skill", "expires_on": "2026-04-15"}
    ]
    code, _payload, err = run_json(db_path, capsys, "report", "skills_expiring")
    assert code == 2
    assert "--until" in err
    other = run("team add --name 'PQ CLI Other Team' --max-size 3")
    result = run(
        f"action move_agent_team --agent AGT-0001 --team {other['code']} --joined-on 2026-02-04"
    )
    assert result["result"] == {"member": "TMB-0002", "left": 1}
    code, payload, _err = run_json(db_path, capsys, "report", "team_capacity_headroom_by_team")
    assert code == 0
    assert payload["alerts"] == 0
    assert [(r["team"], r["max_size"], r["members"]) for r in payload["rows"]] == [
        ("PQ CLI Other Team", 3, 1),
        ("PQ CLI Team", 1, 0),
    ]
    code, _payload, _err = run_json(db_path, capsys, "report", "pq_no_such_report")
    assert code == 2
