"""Seeded exact-figure operations for the quality and campaigns groups.

Each scenario names its own records and asserts the precise rows,
counts, averages, statuses, and refusal codes those records produce.
"""

import json

import pytest

from callline import records
from callline.actions import run_action
from callline.errors import CalllineError
from callline.registry import ENTITIES
from callline.reports_engine import run_report
from callline.store import Store
from harness import ACTOR, Seeder, run_json

LIFECYCLE_CASES = (
    "qa_evaluation:draft:calibrated qa_evaluation:draft:final qa_evaluation:submitted:final "
    "qa_evaluation:calibrated:submitted qa_evaluation:final:disputed "
    "coaching_session:completed:scheduled coaching_session:missed:completed "
    "coaching_session:cancelled:completed training_course:draft:running "
    "training_course:completed:open training_course:archived:open "
    "training_enrollment:enrolled:passed training_enrollment:passed:attending "
    "training_enrollment:dropped:enrolled performance_review:draft:acknowledged "
    "performance_review:closed:shared qa_criterion:draft:retired qa_criterion:retired:active "
    "campaign:draft:paused campaign:draft:completed campaign:completed:active "
    "campaign:cancelled:active campaign_list:loading:in_use campaign_list:ready:exhausted "
    "campaign_list:archived:ready lead:new:contacted lead:new:converted lead:converted:queued "
    "lead:do_not_call:queued lead_attempt:verified:recorded script:draft:active "
    "script:retired:approved knowledge_article:draft:review_due "
    "knowledge_article:archived:published"
)
RANGE_CASES = (
    "qa_evaluation:score:101 qa_evaluation:score:-1 qa_criterion:weight:101 "
    "performance_review:rating:0 performance_review:rating:6 lead:priority:0 "
    "lead:priority:10 training_course:capacity:-1 campaign:budget:-500"
)


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def status(store, entity, code):
    return records.get_record(store, entity, code)["status"]


def refused(code, fn, *args, **kwargs):
    with pytest.raises(CalllineError) as caught:
        fn(*args, **kwargs)
    assert caught.value.code == code


def walk(store, entity, record, target):
    chain = list(ENTITIES[entity].statuses)
    for step in chain[1 : chain.index(target) + 1]:
        record = records.transition_record(store, entity, record["code"], step, ACTOR)
    assert record["status"] == target
    return record


def rows(store, name, **params):
    result = run_report(store, name, params)
    assert result["report"] == name and result["row_count"] == len(result["rows"])
    return result


def agent(seeder, name):
    return seeder.seed("agent", name=name, email=f"{name}@example.test", employee_no=name)


def qa(store, seeder, who, evaluator, score, target="final", at=None):
    values = {"agent": who["id"], "evaluator": evaluator["id"], "score": score}
    if at is not None:
        values["evaluated_at"] = at
    return walk(store, "qa_evaluation", seeder.seed("qa_evaluation", **values), target)


def coaching(store, seeder, who, coach, target="scheduled", outcome=None):
    values = {"agent": who["id"], "coach": coach["id"]}
    if outcome is not None:
        values["outcome"] = outcome
    return walk(store, "coaching_session", seeder.seed("coaching_session", **values), target)


def course(store, seeder, name, capacity=10, target="draft"):
    rec = seeder.seed("training_course", name=name, capacity=capacity)
    return walk(store, "training_course", rec, target)


def enrol(store, seeder, on_course, who, target="enrolled"):
    rec = seeder.seed("training_enrollment", course=on_course["id"], agent=who["id"])
    return walk(store, "training_enrollment", rec, target)


def campaign(store, seeder, name, target="draft", budget=10000, conversions=10):
    rec = seeder.seed("campaign", name=name, budget=budget, target_conversions=conversions)
    return walk(store, "campaign", rec, target)


def camp_list(store, seeder, owner, name, target="loading", source="purchased", count=100):
    rec = seeder.seed(
        "campaign_list", campaign=owner["id"], name=name, source=source, record_count=count
    )
    return walk(store, "campaign_list", rec, target)


def lead(store, seeder, on_list, name, target="new", attempts=0):
    rec = seeder.seed("lead", list=on_list["id"], name=name, attempts=attempts)
    return walk(store, "lead", rec, target)


def script(store, seeder, name, target="draft", version=1, queue=None):
    values = {"name": name, "version": version}
    if queue is not None:
        values["queue"] = queue["id"]
    return walk(store, "script", seeder.seed("script", **values), target)


def article(store, seeder, title, due, target="published"):
    rec = seeder.seed("knowledge_article", title=title, category="billing", review_due_on=due)
    return walk(store, "knowledge_article", rec, target)


def test_qa_reports_exact(store, seeder):
    ada, ben, cid, eve = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Eve"))
    for score, target in [
        (90, "final"),
        (70, "calibrated"),
        (80, "final"),
        (79, "final"),
        (100, "final"),
        (10, "draft"),
        (20, "submitted"),
    ]:
        qa(store, seeder, ada, eve, score, target)
    late = qa(store, seeder, ada, eve, 41, "disputed", at="2026-02-12 09:00")
    qa(store, seeder, ben, eve, 61, "final")
    qa(store, seeder, ben, eve, 10, "calibrated")
    early = qa(store, seeder, ben, eve, 57, "disputed", at="2026-02-11 09:00")
    qa(store, seeder, cid, eve, 40, "final")
    result = rows(store, "qa_scores_by_agent")
    assert result["alerts"] == 0
    assert result["rows"] == [
        {"agent": "Ada", "evaluations": 5, "avg_score": 83.8},
        {"agent": "Cid", "evaluations": 1, "avg_score": 40.0},
        {"agent": "Ben", "evaluations": 2, "avg_score": 35.5},
    ]
    pass_rate = rows(store, "qa_pass_rate_by_agent")["rows"]
    assert pass_rate[0] == {"agent": "Ada", "evaluations": 4, "passes": 3}
    assert {r["agent"]: (r["evaluations"], r["passes"]) for r in pass_rate} == {
        "Ada": (4, 3),
        "Ben": (1, 0),
        "Cid": (1, 0),
    }
    disputes = rows(store, "qa_disputes")
    assert disputes["alerts"] == 2
    assert disputes["rows"] == [
        {"code": early["code"], "agent": "Ben", "score": 57, "evaluated_at": "2026-02-11 09:00"},
        {"code": late["code"], "agent": "Ada", "score": 41, "evaluated_at": "2026-02-12 09:00"},
    ]
    for below, expected in [
        (70, [("Ben", 35.5, 2), ("Cid", 40.0, 1)]),
        (40, [("Ben", 35.5, 2)]),
        (35, []),
    ]:
        found = rows(store, "low_qa_scores", below=below)["rows"]
        assert [(r["agent"], r["avg_score"], r["evaluations"]) for r in found] == expected


def test_coaching_training_review_criteria_reports_exact(store, seeder):
    cara, dan = agent(seeder, "Cara"), agent(seeder, "Dan")
    pupils = [agent(seeder, f"Pupil{n}") for n in range(5)]
    coaching(store, seeder, pupils[0], cara, "completed", outcome="improved")
    coaching(store, seeder, pupils[1], cara, "completed", outcome="improved")
    coaching(store, seeder, pupils[2], cara, "completed", outcome="no_change")
    coaching(store, seeder, pupils[3], cara, "scheduled", outcome="improved")
    coaching(store, seeder, pupils[4], dan, "missed", outcome="improved")
    assert rows(store, "coaching_by_coach")["rows"] == [
        {"coach": "Cara", "sessions": 4, "completed": 3},
        {"coach": "Dan", "sessions": 1, "completed": 0},
    ]
    assert rows(store, "coaching_outcomes")["rows"] == [
        {"outcome": "improved", "sessions": 2},
        {"outcome": "no_change", "sessions": 1},
    ]
    big = course(store, seeder, "De-escalation", capacity=12)
    course(store, seeder, "Billing basics", capacity=5)
    people = [agent(seeder, f"Trainee{n}") for n in range(6)]
    targets = ["enrolled", "enrolled", "attending", "passed", "failed", "dropped"]
    [enrol(store, seeder, big, who, t) for who, t in zip(people, targets, strict=True)]
    assert rows(store, "training_fill")["rows"] == [
        {"course": "De-escalation", "capacity": 12, "enrolled": 3},
        {"course": "Billing basics", "capacity": 5, "enrolled": 0},
    ]
    assert rows(store, "training_pass_rate")["rows"] == [
        {"course": "De-escalation", "passed": 1, "failed": 1},
        {"course": "Billing basics", "passed": 0, "failed": 0},
    ]
    who, reviewer = agent(seeder, "Reviewed"), agent(seeder, "Reviewer")
    for rating, target in [
        (5, "shared"),
        (5, "acknowledged"),
        (3, "closed"),
        (3, "shared"),
        (1, "draft"),
    ]:
        rec = seeder.seed(
            "performance_review", agent=who["id"], reviewer=reviewer["id"], rating=rating
        )
        walk(store, "performance_review", rec, target)
    assert rows(store, "reviews_by_rating")["rows"] == [
        {"rating": 3, "reviews": 2},
        {"rating": 5, "reviews": 2},
    ]
    for name, category, weight, critical, target in [
        ("greeting-open", "greeting", 30, True, "active"),
        ("greeting-close", "greeting", 20, False, "active"),
        ("empathy-listen", "empathy", 50, True, "active"),
        ("empathy-draft", "empathy", 99, True, "draft"),
        ("greeting-old", "greeting", 40, True, "retired"),
    ]:
        rec = seeder.seed(
            "qa_criterion", name=name, category=category, weight=weight, critical=critical
        )
        walk(store, "qa_criterion", rec, target)
    assert rows(store, "qa_criteria_weights")["rows"] == [
        {"category": "empathy", "criteria": 1, "total_weight": 50, "critical": 1},
        {"category": "greeting", "criteria": 2, "total_weight": 50, "critical": 1},
    ]


def test_campaign_reports_exact(store, seeder):
    main = campaign(store, seeder, "Main drive", "active", budget=50000, conversions=10)
    side = campaign(store, seeder, "Side drive", "paused", budget=7000, conversions=4)
    campaign(store, seeder, "Spring push", "draft", budget=11111)
    campaign(store, seeder, "Summer push", "draft", budget=18889)
    empty = campaign(store, seeder, "Empty drive", "draft", budget=10000, conversions=7)
    assert rows(store, "campaigns_by_status")["rows"] == [
        {"status": "active", "campaigns": 1, "budget_cents": 50000},
        {"status": "draft", "campaigns": 3, "budget_cents": 40000},
        {"status": "paused", "campaigns": 1, "budget_cents": 7000},
    ]
    first = camp_list(store, seeder, main, "main-one", source="purchased", count=1500)
    second = camp_list(store, seeder, main, "main-two", source="purchased", count=2500)
    side_list = camp_list(store, seeder, side, "side-list", source="partner", count=3999)
    camp_list(store, seeder, empty, "organic-a", source="organic", count=700)
    assert rows(store, "lists_by_source")["rows"] == [
        {"source": "purchased", "lists": 2, "records": 4000},
        {"source": "partner", "lists": 1, "records": 3999},
        {"source": "organic", "lists": 1, "records": 700},
    ]
    for name in ("WonA", "WonB"):
        lead(store, seeder, first, name, "converted")
    for name in ("GoneA", "GoneB"):
        lead(store, seeder, first, name, "do_not_call")
    lead(store, seeder, second, "WonC", "converted")
    pending = lead(store, seeder, second, "Pending", "new")
    lead(store, seeder, second, "Talking", "contacted")
    lead(store, seeder, second, "GoneC", "do_not_call")
    for name in ("SideA", "SideB"):
        lead(store, seeder, side_list, name, "converted")
    for name in ("QueuedA", "QueuedB"):
        lead(store, seeder, side_list, name, "queued")
    funnel = rows(store, "lead_funnel")["rows"]
    assert funnel[0] == {"status": "converted", "leads": 5}
    assert {r["status"]: r["leads"] for r in funnel} == {
        "converted": 5,
        "do_not_call": 3,
        "queued": 2,
        "new": 1,
        "contacted": 1,
    }
    conversion = rows(store, "campaign_conversion")["rows"]
    assert conversion[:2] == [
        {"campaign": "Main drive", "target_conversions": 10, "converted": 3},
        {"campaign": "Side drive", "target_conversions": 4, "converted": 2},
    ]
    assert {r["campaign"]: r["converted"] for r in conversion} == {
        "Main drive": 3,
        "Side drive": 2,
        "Spring push": 0,
        "Summer push": 0,
        "Empty drive": 0,
    }
    assert rows(store, "lead_conversion_by_campaign")["rows"] == [
        {"campaign": "Main drive", "leads": 8, "converted": 3},
        {"campaign": "Side drive", "leads": 4, "converted": 2},
    ]
    opt_outs = rows(store, "do_not_call_leads")
    assert opt_outs["alerts"] == 2
    assert opt_outs["rows"] == [
        {"list": "main-one", "leads": 2},
        {"list": "main-two", "leads": 1},
    ]
    caller = agent(seeder, "Caller")
    for outcome in ["no_answer"] * 3 + ["busy"] * 2 + ["converted", "refused"]:
        seeder.seed("lead_attempt", lead=pending["id"], agent=caller["id"], outcome=outcome)
    for report_name in ("lead_attempt_outcomes", "attempts_by_outcome"):
        found = rows(store, report_name)["rows"]
        assert found[0] == {"outcome": "no_answer", "attempts": 3}
        assert {r["outcome"]: r["attempts"] for r in found} == {
            "no_answer": 3,
            "busy": 2,
            "converted": 1,
            "refused": 1,
        }


def test_scripts_and_knowledge_reports_exact(store, seeder):
    queue = seeder.seed("queue", name="Sales queue")
    script(store, seeder, "alpha-opening", "active", version=3, queue=queue)
    script(store, seeder, "beta-closing", "active", version=1)  # no queue bound
    script(store, seeder, "gamma-draft", "approved", version=2, queue=queue)  # not live
    script(store, seeder, "delta-old", "retired", version=9, queue=queue)  # not live
    assert rows(store, "scripts_live")["rows"] == [
        {"queue": "Sales queue", "script": "alpha-opening", "version": 3},
        {"queue": None, "script": "beta-closing", "version": 1},
    ]
    article(store, seeder, "Refunds", "2026-05-01", "published")
    article(store, seeder, "Warranties", "2026-06-01", "review_due")  # boundary day
    article(store, seeder, "Shipping", "2026-06-02", "published")  # after the window
    article(store, seeder, "Unpublished", "2026-04-01", "draft")  # excluded
    article(store, seeder, "Retired guide", "2026-04-15", "archived")  # excluded
    assert rows(store, "knowledge_review_due", until="2026-06-01")["rows"] == [
        {"title": "Refunds", "category": "billing", "review_due_on": "2026-05-01"},
        {"title": "Warranties", "category": "billing", "review_due_on": "2026-06-01"},
    ]


def test_finalise_qa_exact_and_refusals(store, seeder):
    ada, eve = agent(seeder, "Ada"), agent(seeder, "Eve")
    ev = qa(store, seeder, ada, eve, 83, "calibrated")
    assert act(store, "finalise_qa", evaluation=ev["code"]) == {
        "evaluation": ev["code"],
        "score": 83,
    }
    assert status(store, "qa_evaluation", ev["code"]) == "final"
    for target in ("draft", "submitted", "final"):
        other = qa(store, seeder, ada, eve, 83, target)
        refused("bad_transition", act, store, "finalise_qa", evaluation=other["code"])
        assert status(store, "qa_evaluation", other["code"]) == target


def test_complete_coaching_exact_and_refusals(store, seeder):
    ada, coach = agent(seeder, "Ada"), agent(seeder, "Cara")
    session = seeder.seed(
        "coaching_session", agent=ada["id"], coach=coach["id"], scheduled_at="2026-02-10 09:00"
    )
    refused(
        "missing_param",
        act,
        store,
        "complete_coaching",
        session=session["code"],
        outcome="improved",
    )
    refused(
        "coaching_parties",
        act,
        store,
        "complete_coaching",
        session=session["code"],
        outcome="improved",
        completed_at="2026-02-10 08:59",
    )
    result = act(
        store,
        "complete_coaching",
        session=session["code"],
        outcome="improved",
        completed_at="2026-02-10 10:30",
    )
    assert result == {"session": session["code"], "outcome": "improved"}
    done = records.get_record(store, "coaching_session", session["code"])
    assert (done["status"], done["completed_at"]) == ("completed", "2026-02-10 10:30")
    for target in ("completed", "missed", "cancelled"):
        other = coaching(store, seeder, ada, coach, target, outcome="original")
        refused(
            "bad_transition",
            act,
            store,
            "complete_coaching",
            session=other["code"],
            outcome="overwritten",
            completed_at="2026-02-20 10:00",
        )
        kept = records.get_record(store, "coaching_session", other["code"])
        assert (kept["status"], kept["outcome"]) == (target, "original")  # rolled back


def test_enrol_agent_exact_duplicate_full_and_release(store, seeder):
    on_course = course(store, seeder, "Tiny class", capacity=1, target="open")
    ada, ben = agent(seeder, "Ada"), agent(seeder, "Ben")
    result = act(
        store,
        "enrol_agent",
        course=on_course["code"],
        agent=ada["code"],
        enrolled_on="2026-02-15",
    )
    assert result["enrollment"].startswith("TRE-")
    enrollment = records.get_record(store, "training_enrollment", result["enrollment"])
    assert (enrollment["course"], enrollment["agent"]) == (on_course["id"], ada["id"])
    assert (enrollment["enrolled_on"], enrollment["status"]) == ("2026-02-15", "enrolled")
    refused(
        "duplicate_value",
        act,
        store,
        "enrol_agent",
        course=on_course["code"],
        agent=ada["code"],
        enrolled_on="2026-02-16",
    )
    refused(
        "course_capacity",
        act,
        store,
        "enrol_agent",
        course=on_course["code"],
        agent=ben["code"],
        enrolled_on="2026-02-16",
    )
    for release in ("dropped", "passed", "failed"):
        seat = course(store, seeder, f"One seat {release}", capacity=1, target="open")
        enrol(store, seeder, seat, ada, release)
        freed = act(
            store,
            "enrol_agent",
            course=seat["code"],
            agent=ben["code"],
            enrolled_on="2026-02-16",
        )
        assert status(store, "training_enrollment", freed["enrollment"]) == "enrolled"


def test_start_and_pause_campaign_exact_and_refusals(store, seeder):
    owner = campaign(store, seeder, "Launch")
    camp_list(store, seeder, owner, "ready-a", "ready")
    camp_list(store, seeder, owner, "working-b", "in_use")
    camp_list(store, seeder, owner, "loading-c", "loading")  # not counted as ready
    camp_list(store, seeder, owner, "spent-d", "exhausted")  # not counted either
    assert act(store, "start_campaign", campaign=owner["code"]) == {
        "campaign": owner["code"],
        "ready_lists": 2,
    }
    assert status(store, "campaign", owner["code"]) == "active"
    refused("bad_transition", act, store, "start_campaign", campaign=owner["code"])
    assert act(store, "pause_campaign", campaign=owner["code"], reason="list quality") == {
        "campaign": owner["code"]
    }
    paused = records.get_record(store, "campaign", owner["code"])
    assert paused["status"] == "paused"
    assert "active->paused: list quality" in paused["notes"]
    assert act(store, "start_campaign", campaign=owner["code"])["ready_lists"] == 2
    assert status(store, "campaign", owner["code"]) == "active"  # resumed from paused
    refused("missing_param", act, store, "pause_campaign", campaign=owner["code"])
    for target in ("draft", "paused", "completed", "cancelled"):
        other = campaign(store, seeder, f"Cannot pause {target}", target)
        refused(
            "bad_transition", act, store, "pause_campaign", campaign=other["code"], reason="why not"
        )
        assert status(store, "campaign", other["code"]) == target
    done = campaign(store, seeder, "Finished", "completed")
    camp_list(store, seeder, done, "ready-b", "ready")
    refused("bad_transition", act, store, "start_campaign", campaign=done["code"])


@pytest.mark.parametrize("list_target", [None, "loading", "exhausted", "archived"])
def test_start_campaign_without_ready_list_refused(store, seeder, list_target):
    owner = campaign(store, seeder, "Not ready")
    if list_target is not None:
        camp_list(store, seeder, owner, "only-list", list_target)
    refused("campaign_not_ready", act, store, "start_campaign", campaign=owner["code"])
    assert status(store, "campaign", owner["code"]) == "draft"


def test_approve_script_and_ready_list_exact_and_refusals(store, seeder):
    draft = script(store, seeder, "opening-v4", "draft", version=4)
    assert act(store, "approve_script", script=draft["code"]) == {"script": draft["code"]}
    assert status(store, "script", draft["code"]) == "approved"
    for target in ("approved", "active", "retired"):
        other = script(store, seeder, f"settled-{target}", target)
        refused("bad_transition", act, store, "approve_script", script=other["code"])
        assert status(store, "script", other["code"]) == target
    owner = campaign(store, seeder, "Lists")
    loading = camp_list(store, seeder, owner, "fresh-list", "loading")
    assert act(store, "ready_campaign_list", list=loading["code"]) == {"list": loading["code"]}
    assert status(store, "campaign_list", loading["code"]) == "ready"
    for target in ("ready", "in_use", "exhausted", "archived"):
        other = camp_list(store, seeder, owner, f"settled-{target}", target)
        refused("bad_transition", act, store, "ready_campaign_list", list=other["code"])
        assert status(store, "campaign_list", other["code"]) == target


@pytest.mark.parametrize("outcome", ["no_answer", "busy", "callback", "refused", "wrong_number"])
def test_record_lead_attempt_non_converted(store, seeder, outcome):
    on_list = camp_list(store, seeder, campaign(store, seeder, "Calls"), "call-list")
    target = lead(store, seeder, on_list, "Prospect", "queued", attempts=2)
    caller = agent(seeder, "Caller")
    result = act(
        store,
        "record_lead_attempt",
        lead=target["code"],
        agent=caller["code"],
        attempted_at="2026-02-21 11:00",
        outcome=outcome,
    )
    assert result["attempts"] == 3 and result["attempt"].startswith("LAT-")
    updated = records.get_record(store, "lead", target["code"])
    assert (updated["attempts"], updated["status"]) == (3, "queued")
    assert updated["last_attempt_at"] == "2026-02-21 11:00"
    attempt = records.get_record(store, "lead_attempt", result["attempt"])
    assert (attempt["lead"], attempt["agent"]) == (target["id"], caller["id"])
    assert (attempt["outcome"], attempt["status"]) == (outcome, "recorded")


CONVERTED_CASES = (
    "new:converted queued:converted contacted:converted converted:converted "
    "exhausted:exhausted do_not_call:do_not_call"
)


@pytest.mark.parametrize("case", CONVERTED_CASES.split())
def test_record_lead_attempt_converted(store, seeder, case):
    target, expected = case.split(":")
    on_list = camp_list(store, seeder, campaign(store, seeder, "Calls"), "call-list")
    prospect = lead(store, seeder, on_list, "Prospect", target, attempts=1)
    caller = agent(seeder, "Caller")
    result = act(
        store,
        "record_lead_attempt",
        lead=prospect["code"],
        agent=caller["code"],
        attempted_at="2026-02-21 12:00",
        outcome="converted",
    )
    assert result["attempts"] == 2
    assert status(store, "lead", prospect["code"]) == expected


def test_record_lead_attempt_bad_outcome_and_cap(store, seeder):
    on_list = camp_list(store, seeder, campaign(store, seeder, "Calls"), "call-list")
    prospect = lead(store, seeder, on_list, "Prospect", "contacted", attempts=5)
    caller = agent(seeder, "Caller")

    def attempt(at, outcome):
        return act(
            store,
            "record_lead_attempt",
            lead=prospect["code"],
            agent=caller["code"],
            attempted_at=at,
            outcome=outcome,
        )

    refused("bad_choice", attempt, "2026-02-21 14:00", "shouted")
    kept = records.get_record(store, "lead", prospect["code"])
    assert (kept["attempts"], kept["last_attempt_at"]) == (5, None)  # rolled back
    assert rows(store, "lead_attempt_outcomes")["rows"] == []
    assert attempt("2026-02-21 15:00", "no_answer")["attempts"] == 6  # sixth is fine
    refused("lead_attempts", attempt, "2026-02-21 16:00", "no_answer")
    kept = records.get_record(store, "lead", prospect["code"])
    assert (kept["attempts"], kept["last_attempt_at"]) == (6, "2026-02-21 15:00")
    assert rows(store, "attempts_by_outcome")["rows"] == [
        {"outcome": "no_answer", "attempts": 1},
    ]


def test_qa_and_coaching_parties_refused(store, seeder):
    ada, eve, coach = agent(seeder, "Ada"), agent(seeder, "Eve"), agent(seeder, "Cara")
    refused(
        "qa_parties", seeder.seed, "qa_evaluation", agent=ada["id"], evaluator=ada["id"], score=50
    )
    ev = qa(store, seeder, ada, eve, 50, "draft")
    refused(
        "qa_parties",
        records.update_record,
        store,
        "qa_evaluation",
        ev["code"],
        {"evaluator": ada["id"]},
        ACTOR,
    )
    assert records.get_record(store, "qa_evaluation", ev["code"])["evaluator"] == eve["id"]
    refused("coaching_parties", seeder.seed, "coaching_session", agent=ada["id"], coach=ada["id"])
    refused(
        "coaching_parties",
        seeder.seed,
        "coaching_session",
        agent=ada["id"],
        coach=coach["id"],
        scheduled_at="2026-02-10 09:00",
        completed_at="2026-02-10 08:00",
    )
    on_time = seeder.seed(
        "coaching_session",
        agent=ada["id"],
        coach=coach["id"],
        scheduled_at="2026-02-10 09:00",
        completed_at="2026-02-10 09:00",
    )
    assert on_time["completed_at"] == on_time["scheduled_at"]  # equal times allowed


def test_course_capacity_and_lead_attempts_validators(store, seeder):
    on_course = course(store, seeder, "Two seats", capacity=2, target="open")
    people = [agent(seeder, f"Seat{n}") for n in range(3)]
    enrol(store, seeder, on_course, people[0], "enrolled")
    attending = enrol(store, seeder, on_course, people[1], "attending")
    refused("course_capacity", enrol, store, seeder, on_course, people[2], "enrolled")
    updated = records.update_record(
        store, "training_enrollment", attending["code"], {"score": 77}, ACTOR
    )
    assert updated["score"] == 77  # an existing seat is not double-counted
    records.transition_record(store, "training_enrollment", attending["code"], "dropped", ACTOR)
    assert enrol(store, seeder, on_course, people[2], "enrolled")["status"] == "enrolled"
    on_list = camp_list(store, seeder, campaign(store, seeder, "Caps"), "cap-list")
    assert lead(store, seeder, on_list, "AtCap", attempts=6)["attempts"] == 6
    for attempts in (7, 25):
        refused(
            "lead_attempts", lead, store, seeder, on_list, f"OverCap{attempts}", attempts=attempts
        )
    prospect = lead(store, seeder, on_list, "Prospect", attempts=6)
    refused(
        "lead_attempts",
        records.update_record,
        store,
        "lead",
        prospect["code"],
        {"attempts": 7},
        ACTOR,
    )
    assert records.get_record(store, "lead", prospect["code"])["attempts"] == 6


def test_date_order_uniqueness_and_reference_refusals(store, seeder):
    refused(
        "date_order",
        seeder.seed,
        "campaign",
        name="Backwards",
        starts_on="2026-04-01",
        ends_on="2026-03-31",
    )
    same_day = seeder.seed("campaign", name="One day", starts_on="2026-04-01", ends_on="2026-04-01")
    assert same_day["starts_on"] == same_day["ends_on"]  # equal dates allowed
    ada, reviewer = agent(seeder, "Ada"), agent(seeder, "Ruth")
    refused(
        "date_order",
        seeder.seed,
        "performance_review",
        agent=ada["id"],
        reviewer=reviewer["id"],
        period_start="2026-03-31",
        period_end="2026-01-01",
        rating=4,
    )
    seeder.seed("qa_criterion", name="greeting", category="opening", weight=10)
    refused(
        "duplicate_value",
        seeder.seed,
        "qa_criterion",
        name="greeting",
        category="closing",
        weight=20,
    )
    course(store, seeder, "Same course")
    refused("duplicate_value", course, store, seeder, "Same course")
    article(store, seeder, "Same title", "2026-05-01")
    refused("duplicate_value", article, store, seeder, "Same title", "2026-06-01")
    script(store, seeder, "opening", version=1)
    refused("duplicate_value", script, store, seeder, "opening", version=1)
    assert script(store, seeder, "opening", version=2)["version"] == 2
    refused(
        "bad_reference", seeder.seed, "qa_evaluation", agent=9999, evaluator=ada["id"], score=50
    )
    refused("missing_field", records.create_record, store, "script", {"name": "incomplete"}, ACTOR)


@pytest.mark.parametrize("case", RANGE_CASES.split())
def test_field_ranges_refused(store, seeder, case):
    entity, field, value = case.split(":")
    values = {field: int(value)}
    if entity == "lead":  # a lead needs its list before the range check matters
        values["list"] = camp_list(store, seeder, campaign(store, seeder, "Ranges"), "range-list")[
            "id"
        ]
    refused("out_of_range", seeder.seed, entity, **values)


@pytest.mark.parametrize("case", LIFECYCLE_CASES.split())
def test_lifecycle_refusals(store, seeder, case):
    entity, start, target = case.split(":")
    record = walk(store, entity, seeder.seed(entity), start)
    refused(
        "bad_transition", records.transition_record, store, entity, record["code"], target, ACTOR
    )
    assert status(store, entity, record["code"]) == start


def test_dispute_round_trip_list_chain_and_unknown_status(store, seeder):
    ada, eve = agent(seeder, "Ada"), agent(seeder, "Eve")
    ev = qa(store, seeder, ada, eve, 64, "disputed")
    records.transition_record(store, "qa_evaluation", ev["code"], "calibrated", ACTOR)
    assert act(store, "finalise_qa", evaluation=ev["code"])["score"] == 64
    on_list = camp_list(store, seeder, campaign(store, seeder, "Chain"), "chain-list", "ready")
    for step in ("in_use", "exhausted", "archived"):
        moved = records.transition_record(store, "campaign_list", on_list["code"], step, ACTOR)
        assert moved["status"] == step
    draft = script(store, seeder, "status-check")
    refused("bad_status", records.transition_record, store, "script", draft["code"], "live", ACTOR)
    assert status(store, "script", draft["code"]) == "draft"


# --------------------------------------------------------------------------- CLI


def seed_cli_db(db_path):
    """Seed through the domain creators, then close so the CLI owns the file."""
    store = Store.open(db_path)
    try:
        seeder = Seeder(store)
        ada, eve, coach = agent(seeder, "Ada"), agent(seeder, "Eve"), agent(seeder, "Cara")
        ev = qa(store, seeder, ada, eve, 91, "calibrated")
        session = coaching(store, seeder, ada, coach, "scheduled")
        on_course = course(store, seeder, "CLI course", capacity=3, target="open")
        owner = campaign(store, seeder, "CLI drive", budget=43210)
        on_list = camp_list(store, seeder, owner, "cli-list", "loading", count=250)
        prospect = lead(store, seeder, on_list, "CliProspect", "new")
        draft = script(store, seeder, "cli-opening", "draft", version=7)
        return {
            "ada": ada["code"],
            "evaluation": ev["code"],
            "session": session["code"],
            "course": on_course["code"],
            "campaign": owner["code"],
            "list": on_list["code"],
            "lead": prospect["code"],
            "script": draft["code"],
        }
    finally:
        store.close()


def cli(db_path, capsys, *argv):
    code, payload, _ = run_json(db_path, capsys, *argv)
    assert code == 0, argv
    return payload


def test_cli_quality_and_campaign_actions(db_path, capsys):
    codes = seed_cli_db(db_path)
    payload = cli(db_path, capsys, "action", "finalise_qa", "--evaluation", codes["evaluation"])
    assert payload == {
        "action": "finalise_qa",
        "result": {"evaluation": codes["evaluation"], "score": 91},
    }
    payload = cli(
        db_path,
        capsys,
        "action",
        "complete_coaching",
        "--session",
        codes["session"],
        "--outcome",
        "improved",
        "--completed-at",
        "2026-02-20 10:00",
    )
    assert payload["result"] == {"session": codes["session"], "outcome": "improved"}
    payload = cli(
        db_path,
        capsys,
        "action",
        "enrol_agent",
        "--course",
        codes["course"],
        "--agent",
        codes["ada"],
        "--enrolled-on",
        "2026-02-21",
    )
    assert payload["result"]["enrollment"].startswith("TRE-")
    payload = cli(db_path, capsys, "report", "qa_scores_by_agent")
    assert payload["rows"] == [{"agent": "Ada", "avg_score": 91.0, "evaluations": 1}]
    # The only list is still loading, so starting is refused with its code.
    code, payload, err = run_json(
        db_path, capsys, "action", "start_campaign", "--campaign", codes["campaign"]
    )
    assert (code, payload) == (1, None)
    assert json.loads(err)["error"] == "campaign_not_ready"
    payload = cli(db_path, capsys, "action", "ready_campaign_list", "--list", codes["list"])
    assert payload["result"] == {"list": codes["list"]}
    payload = cli(db_path, capsys, "action", "start_campaign", "--campaign", codes["campaign"])
    assert payload["result"] == {"campaign": codes["campaign"], "ready_lists": 1}
    payload = cli(
        db_path,
        capsys,
        "action",
        "record_lead_attempt",
        "--lead",
        codes["lead"],
        "--agent",
        codes["ada"],
        "--attempted-at",
        "2026-02-22 09:00",
        "--outcome",
        "converted",
    )
    assert payload["result"]["attempts"] == 1
    payload = cli(
        db_path,
        capsys,
        "action",
        "pause_campaign",
        "--campaign",
        codes["campaign"],
        "--reason",
        "cli pause",
    )
    assert payload["result"] == {"campaign": codes["campaign"]}
    payload = cli(db_path, capsys, "action", "approve_script", "--script", codes["script"])
    assert payload["result"] == {"script": codes["script"]}
    payload = cli(db_path, capsys, "report", "campaigns_by_status")
    assert payload["rows"] == [{"budget_cents": 43210, "campaigns": 1, "status": "paused"}]
    payload = cli(db_path, capsys, "lead", "show", codes["lead"])
    assert (payload["status"], payload["attempts"]) == ("converted", 1)


def test_cli_entity_leaves_and_alert_report(db_path, capsys):
    codes = seed_cli_db(db_path)
    payload = cli(
        db_path,
        capsys,
        "qa_criterion",
        "add",
        "--name",
        "cli-greeting",
        "--category",
        "greeting",
        "--weight",
        "35",
        "--critical",
        "true",
    )
    assert payload["code"].startswith("QAC-")
    assert (payload["weight"], payload["critical"], payload["status"]) == (35, 1, "draft")
    payload = cli(db_path, capsys, "qa_criterion", "transition", payload["code"], "active")
    assert payload["status"] == "active"
    payload = cli(db_path, capsys, "qa_criterion", "list", "--status", "active")
    assert payload["total"] == 1 and payload["rows"][0]["name"] == "cli-greeting"
    store = Store.open(db_path)  # a disputed evaluation makes the alert report exit 1
    try:
        seeder = Seeder(store)
        ada = records.get_record(store, "agent", codes["ada"])
        qa(store, seeder, ada, agent(seeder, "SecondEve"), 33, "disputed", at="2026-02-23 09:00")
    finally:
        store.close()
    code, payload, _ = run_json(db_path, capsys, "report", "qa_disputes")
    assert code == 1 and payload["alerts"] == 1 and payload["rows"][0]["score"] == 33
    payload = cli(db_path, capsys, "report", "knowledge_review_due", "--until", "2026-06-01")
    assert payload["rows"] == []
