"""Exact-figure scenarios for the quality-desk reports and actions.

Every scenario seeds named records and asserts whole ordered rows,
alert counts, action payloads, and that refusals change nothing.
Averages are scaled by ten and rates are per-mille integers.
"""

import callline.actions_quality_desk
import callline.reports_quality_desk  # noqa: F401  (registers the reports)
from callline import records
from callline.actions import run_action
from callline.actions_engine import ACTIONS
from callline.reports_engine import REPORTS, run_report
from harness import ACTOR, refused, status_of

REPORT_NAMES = [
    "qa_score_bands",
    "qa_agent_spread",
    "evaluator_calibration_spread",
    "evaluator_vs_centre",
    "critical_failure_exposure_by_agent",
    "critical_weight_concentration",
    "qa_dispute_rate_by_evaluator",
    "coaching_follow_through_by_agent",
    "coaching_topic_follow_through",
    "low_score_coaching_coverage",
    "missed_coaching_by_coach",
    "training_completion_by_skill",
    "training_scores_by_course",
    "certification_expiry_risk",
    "certification_coverage_by_skill",
    "review_rating_drift_by_agent",
    "review_ratings_by_reviewer",
    "survey_vs_qa_gap_by_agent",
    "qa_call_coverage_by_agent",
]
ACTION_NAMES = [
    "dispute_qa_with_reason",
    "complete_coaching_with_outcome",
    "pass_enrollment_score_guard",
    "schedule_coaching_for_low_qa",
    "close_review_acknowledged",
]

PATHS = {
    ("qa_evaluation", "submitted"): ("submitted",),
    ("qa_evaluation", "calibrated"): ("submitted", "calibrated"),
    ("qa_evaluation", "disputed"): ("submitted", "disputed"),
    ("qa_evaluation", "final"): ("submitted", "calibrated", "final"),
    ("coaching_session", "completed"): ("completed",),
    ("coaching_session", "missed"): ("missed",),
    ("coaching_session", "cancelled"): ("cancelled",),
    ("training_course", "open"): ("open",),
    ("training_course", "running"): ("open", "running"),
    ("training_course", "completed"): ("open", "running", "completed"),
    ("training_enrollment", "attending"): ("attending",),
    ("training_enrollment", "passed"): ("attending", "passed"),
    ("training_enrollment", "failed"): ("attending", "passed", "failed"),
    ("training_enrollment", "dropped"): ("dropped",),
    ("performance_review", "shared"): ("shared",),
    ("performance_review", "acknowledged"): ("shared", "acknowledged"),
    ("performance_review", "closed"): ("shared", "acknowledged", "closed"),
    ("qa_criterion", "active"): ("active",),
    ("qa_criterion", "retired"): ("active", "retired"),
    ("skill", "active"): ("active",),
    ("skill", "retired"): ("active", "retired"),
    ("agent_skill", "expired"): ("expired",),
    ("agent_skill", "revoked"): ("revoked",),
    ("call", "completed"): ("ringing", "answered", "completed"),
    ("call", "abandoned"): ("abandoned",),
    ("survey_response", "reviewed"): ("reviewed",),
    ("survey_response", "actioned"): ("reviewed", "actioned"),
}


def walk(store, entity, record, target):
    for step in PATHS.get((entity, target), ()):
        record = records.transition_record(store, entity, record["code"], step, ACTOR)
    assert record["status"] == target
    return record


def act(store, name, **params):
    return run_action(store, name, params, ACTOR)["result"]


def rows(store, name, **params):
    result = run_report(store, name, params)
    assert result["report"] == name and result["row_count"] == len(result["rows"])
    return result


def agent(seeder, name):
    return seeder.seed("agent", name=name, email=f"{name}@example.test", employee_no=name)


def qa(store, seeder, who, evaluator, score, target="final", call=None):
    values = {"agent": who["id"], "evaluator": evaluator["id"], "score": score}
    if call is not None:
        values["call"] = call["id"]
    return walk(store, "qa_evaluation", seeder.seed("qa_evaluation", **values), target)


def coaching(store, seeder, who, coach, topic="empathy", target="scheduled"):
    values = {"agent": who["id"], "coach": coach["id"], "topic": topic}
    return walk(store, "coaching_session", seeder.seed("coaching_session", **values), target)


def skill(store, seeder, name, required=False, target="active"):
    rec = seeder.seed("skill", name=name, category="desk", certification_required=required)
    return walk(store, "skill", rec, target)


def course(store, seeder, name, bound_skill=None, target="draft"):
    values = {"name": name, "capacity": 20}
    if bound_skill is not None:
        values["skill"] = bound_skill["id"]
    return walk(store, "training_course", seeder.seed("training_course", **values), target)


def enrol(store, seeder, on_course, who, target="enrolled", score=None):
    values = {"course": on_course["id"], "agent": who["id"]}
    if score is not None:
        values["score"] = score
    return walk(store, "training_enrollment", seeder.seed("training_enrollment", **values), target)


def criterion(store, seeder, name, category, weight, critical, target="active"):
    rec = seeder.seed(
        "qa_criterion", name=name, category=category, weight=weight, critical=critical
    )
    return walk(store, "qa_criterion", rec, target)


def agent_skill(store, seeder, who, bound, level, certified=None, expires=None, target="active"):
    values = {"agent": who["id"], "skill": bound["id"], "level": level}
    if certified is not None:
        values["certified_on"] = certified
    if expires is not None:
        values["expires_on"] = expires
    return walk(store, "agent_skill", seeder.seed("agent_skill", **values), target)


def review(store, seeder, who, reviewer, rating, start, target="shared"):
    rec = seeder.seed(
        "performance_review",
        agent=who["id"],
        reviewer=reviewer["id"],
        rating=rating,
        period_start=start,
        period_end=start,
    )
    return walk(store, "performance_review", rec, target)


def count_rows(store, table):
    return store.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_quality_desk_registration_and_empty_quiet(store):
    assert {name: REPORTS[name].group for name in REPORT_NAMES} == {
        name: "quality" for name in REPORT_NAMES
    }
    assert {name: ACTIONS[name].group for name in ACTION_NAMES} == {
        name: "quality" for name in ACTION_NAMES
    }
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5
    for name in REPORT_NAMES:
        params = {}
        if name == "certification_expiry_risk":
            params = {"from_date": "2026-01-01", "until_date": "2026-06-30"}
        result = rows(store, name, **params)
        assert result["alerts"] == 0, name
        if name == "qa_score_bands":
            assert result["rows"] == [
                {"band": "below_60", "band_start": 0, "evaluations": 0, "share_per_mille": 0},
                {"band": "60_to_79", "band_start": 60, "evaluations": 0, "share_per_mille": 0},
                {"band": "80_to_89", "band_start": 80, "evaluations": 0, "share_per_mille": 0},
                {"band": "90_to_100", "band_start": 90, "evaluations": 0, "share_per_mille": 0},
            ]
        else:
            assert result["rows"] == [], name


def test_qa_bands_spread_calibration_and_disputes_exact(store, seeder):
    ada, ben, eve, fay = (agent(seeder, n) for n in ("Ada", "Ben", "Eve", "Fay"))
    qa(store, seeder, ada, eve, 95)
    qa(store, seeder, ada, eve, 55)
    qa(store, seeder, ada, eve, 85, "calibrated")
    qa(store, seeder, ada, fay, 75)
    qa(store, seeder, ben, eve, 45)
    qa(store, seeder, ben, eve, 75)
    qa(store, seeder, ben, fay, 100, "calibrated")
    qa(store, seeder, ben, fay, 50, "disputed")
    qa(store, seeder, ada, eve, 40, "disputed")
    qa(store, seeder, ben, eve, 10, "draft")  # excluded everywhere below
    bands = rows(store, "qa_score_bands")
    assert bands["alerts"] == 0
    assert bands["rows"] == [
        {"band": "below_60", "band_start": 0, "evaluations": 2, "share_per_mille": 285},
        {"band": "60_to_79", "band_start": 60, "evaluations": 2, "share_per_mille": 285},
        {"band": "80_to_89", "band_start": 80, "evaluations": 1, "share_per_mille": 142},
        {"band": "90_to_100", "band_start": 90, "evaluations": 2, "share_per_mille": 285},
    ]
    spread = rows(store, "qa_agent_spread")
    assert spread["alerts"] == 2
    assert spread["rows"] == [
        {
            "agent": "Ben",
            "evaluations": 3,
            "avg_score_x10": 733,
            "min_score": 45,
            "max_score": 100,
            "spread": 55,
            "below_60": 1,
        },
        {
            "agent": "Ada",
            "evaluations": 4,
            "avg_score_x10": 775,
            "min_score": 55,
            "max_score": 95,
            "spread": 40,
            "below_60": 1,
        },
    ]
    calibration = rows(store, "evaluator_calibration_spread")
    assert calibration["alerts"] == 1
    assert calibration["rows"] == [
        {
            "evaluator": "Eve",
            "evaluations": 5,
            "agents": 2,
            "avg_score_x10": 710,
            "min_score": 45,
            "max_score": 95,
            "spread": 50,
            "low_scores": 2,
            "high_scores": 1,
        },
        {
            "evaluator": "Fay",
            "evaluations": 2,
            "agents": 2,
            "avg_score_x10": 875,
            "min_score": 75,
            "max_score": 100,
            "spread": 25,
            "low_scores": 0,
            "high_scores": 1,
        },
    ]
    centre = rows(store, "evaluator_vs_centre")
    assert centre["alerts"] == 1
    assert centre["rows"] == [
        {
            "evaluator": "Fay",
            "evaluations": 2,
            "avg_score_x10": 875,
            "centre_avg_x10": 757,
            "gap_x10": 118,
        },
        {
            "evaluator": "Eve",
            "evaluations": 5,
            "avg_score_x10": 710,
            "centre_avg_x10": 757,
            "gap_x10": -47,
        },
    ]
    disputes = rows(store, "qa_dispute_rate_by_evaluator")
    assert disputes["alerts"] == 1
    assert disputes["rows"] == [
        {
            "evaluator": "Fay",
            "evaluations": 3,
            "disputed": 1,
            "dispute_rate_per_mille": 333,
            "disputed_avg_x10": 500,
        },
        {
            "evaluator": "Eve",
            "evaluations": 6,
            "disputed": 1,
            "dispute_rate_per_mille": 166,
            "disputed_avg_x10": 400,
        },
    ]


def test_critical_exposure_and_concentration_exact(store, seeder):
    ada, ben, eve = agent(seeder, "Ada"), agent(seeder, "Ben"), agent(seeder, "Eve")
    for who, score in [(ada, 95), (ada, 55), (ada, 75), (ben, 45), (ben, 75)]:
        qa(store, seeder, who, eve, score)
    qa(store, seeder, ada, eve, 10, "calibrated")  # not final, not a failure here
    criterion(store, seeder, "greeting-open", "greeting", 30, True)
    criterion(store, seeder, "greeting-close", "greeting", 10, False)
    criterion(store, seeder, "empathy-listen", "empathy", 20, True)
    criterion(store, seeder, "empathy-note", "empathy", 30, False)
    criterion(store, seeder, "compliance-check", "compliance", 45, True)
    criterion(store, seeder, "compliance-form", "compliance", 5, False)
    criterion(store, seeder, "empathy-draft", "empathy", 99, True, "draft")
    criterion(store, seeder, "greeting-old", "greeting", 40, True, "retired")
    exposure = rows(store, "critical_failure_exposure_by_agent")
    assert exposure["alerts"] == 2
    assert exposure["rows"] == [
        {
            "agent": "Ben",
            "final_evaluations": 2,
            "critical_failures": 1,
            "failure_share_per_mille": 500,
            "active_critical_criteria": 3,
            "critical_weight": 95,
        },
        {
            "agent": "Ada",
            "final_evaluations": 3,
            "critical_failures": 1,
            "failure_share_per_mille": 333,
            "active_critical_criteria": 3,
            "critical_weight": 95,
        },
    ]
    concentration = rows(store, "critical_weight_concentration")
    assert concentration["alerts"] == 2
    assert concentration["rows"] == [
        {
            "category": "compliance",
            "criteria": 2,
            "critical_criteria": 1,
            "total_weight": 50,
            "critical_weight": 45,
            "critical_share_per_mille": 900,
        },
        {
            "category": "greeting",
            "criteria": 2,
            "critical_criteria": 1,
            "total_weight": 40,
            "critical_weight": 30,
            "critical_share_per_mille": 750,
        },
        {
            "category": "empathy",
            "criteria": 2,
            "critical_criteria": 1,
            "total_weight": 50,
            "critical_weight": 20,
            "critical_share_per_mille": 400,
        },
    ]


def test_coaching_follow_through_and_missed_exact(store, seeder):
    ada, ben, cid, cara, dan = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Cara", "Dan"))
    coaching(store, seeder, ada, cara, "empathy", "completed")
    coaching(store, seeder, ada, cara, "empathy", "missed")
    coaching(store, seeder, ada, dan, "billing", "scheduled")
    coaching(store, seeder, ben, cara, "empathy", "completed")
    coaching(store, seeder, ben, cara, "empathy", "missed")
    coaching(store, seeder, ben, dan, "billing", "missed")
    coaching(store, seeder, ben, dan, "billing", "cancelled")
    coaching(store, seeder, cid, cara, "billing", "scheduled")  # nothing closed yet
    follow = rows(store, "coaching_follow_through_by_agent")
    assert follow["alerts"] == 2
    assert follow["rows"] == [
        {
            "agent": "Ben",
            "sessions": 4,
            "completed": 1,
            "missed": 2,
            "cancelled": 1,
            "scheduled": 0,
            "closed": 4,
            "completion_per_mille": 250,
        },
        {
            "agent": "Ada",
            "sessions": 3,
            "completed": 1,
            "missed": 1,
            "cancelled": 0,
            "scheduled": 1,
            "closed": 2,
            "completion_per_mille": 500,
        },
    ]
    topic = rows(store, "coaching_topic_follow_through")
    assert topic["alerts"] == 2
    assert topic["rows"] == [
        {
            "topic": "billing",
            "sessions": 4,
            "agents": 3,
            "coaches": 2,
            "completed": 0,
            "missed": 1,
            "completion_per_mille": 0,
        },
        {
            "topic": "empathy",
            "sessions": 4,
            "agents": 2,
            "coaches": 1,
            "completed": 2,
            "missed": 2,
            "completion_per_mille": 500,
        },
    ]
    missed = rows(store, "missed_coaching_by_coach")
    assert missed["alerts"] == 1
    assert missed["rows"] == [
        {
            "coach": "Cara",
            "sessions": 5,
            "missed": 2,
            "completed": 2,
            "cancelled": 0,
            "miss_rate_per_mille": 400,
        },
        {
            "coach": "Dan",
            "sessions": 3,
            "missed": 1,
            "completed": 0,
            "cancelled": 1,
            "miss_rate_per_mille": 333,
        },
    ]


def test_low_score_coaching_coverage_exact(store, seeder):
    eve, cara = agent(seeder, "Eve"), agent(seeder, "Cara")
    ada, ben, cid, dee, eli = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee", "Eli"))
    qa(store, seeder, ada, eve, 50)
    qa(store, seeder, ada, eve, 60)
    coaching(store, seeder, ada, cara, "empathy", "completed")
    coaching(store, seeder, ada, cara, "empathy", "scheduled")
    qa(store, seeder, ben, eve, 40)
    qa(store, seeder, ben, eve, 80)
    qa(store, seeder, cid, eve, 69)
    qa(store, seeder, cid, eve, 69)
    coaching(store, seeder, cid, cara, "billing", "missed")
    qa(store, seeder, dee, eve, 70)  # exactly 70 average: not low
    qa(store, seeder, dee, eve, 70)
    qa(store, seeder, eli, eve, 30)
    qa(store, seeder, eli, eve, 100, "calibrated")  # calibrated does not lift final average
    result = rows(store, "low_score_coaching_coverage")
    assert result["alerts"] == 2
    assert result["rows"] == [
        {
            "agent": "Eli",
            "evaluations": 1,
            "avg_score_x10": 300,
            "low_evaluations": 1,
            "coaching_sessions": 0,
            "completed_coaching": 0,
            "uncovered": 1,
        },
        {
            "agent": "Ada",
            "evaluations": 2,
            "avg_score_x10": 550,
            "low_evaluations": 1,
            "coaching_sessions": 2,
            "completed_coaching": 1,
            "uncovered": 0,
        },
        {
            "agent": "Ben",
            "evaluations": 2,
            "avg_score_x10": 600,
            "low_evaluations": 1,
            "coaching_sessions": 0,
            "completed_coaching": 0,
            "uncovered": 1,
        },
        {
            "agent": "Cid",
            "evaluations": 2,
            "avg_score_x10": 690,
            "low_evaluations": 0,
            "coaching_sessions": 1,
            "completed_coaching": 0,
            "uncovered": 0,
        },
    ]


def test_training_by_skill_and_course_scores_exact(store, seeder):
    billing = skill(store, seeder, "Billing")
    empathy = skill(store, seeder, "Empathy")
    billing_one = course(store, seeder, "Billing One", billing)
    billing_two = course(store, seeder, "Billing Two", billing)
    empathy_one = course(store, seeder, "Empathy One", empathy)
    unbound = course(store, seeder, "Unbound Course")
    people = [agent(seeder, f"Trainee{n}") for n in range(10)]
    enrol(store, seeder, billing_one, people[0], "passed", score=90)
    enrol(store, seeder, billing_one, people[1], "passed", score=70)
    enrol(store, seeder, billing_one, people[2], "failed", score=50)
    enrol(store, seeder, billing_one, people[3], "attending", score=65)
    enrol(store, seeder, billing_two, people[4], "failed", score=40)
    enrol(store, seeder, billing_two, people[5], "enrolled")
    enrol(store, seeder, empathy_one, people[6], "passed", score=80)
    enrol(store, seeder, empathy_one, people[7], "dropped", score=30)
    enrol(store, seeder, empathy_one, people[8], "attending")
    enrol(store, seeder, unbound, people[9], "passed", score=100)
    by_skill = rows(store, "training_completion_by_skill")
    assert by_skill["alerts"] == 1
    assert by_skill["rows"] == [
        {
            "skill": "Empathy",
            "courses": 1,
            "enrollments": 3,
            "passed": 1,
            "failed": 0,
            "dropped": 1,
            "in_progress": 1,
            "completion_per_mille": 1000,
            "avg_score_x10": 550,
        },
        {
            "skill": "Billing",
            "courses": 2,
            "enrollments": 6,
            "passed": 2,
            "failed": 2,
            "dropped": 0,
            "in_progress": 2,
            "completion_per_mille": 500,
            "avg_score_x10": 630,
        },
    ]
    scores = rows(store, "training_scores_by_course")
    assert scores["alerts"] == 3
    assert scores["rows"] == [
        {
            "course": "Billing Two",
            "scored_enrollments": 1,
            "avg_score_x10": 400,
            "min_score": 40,
            "max_score": 40,
            "below_60": 1,
            "at_least_80": 0,
            "passed": 0,
            "failed": 1,
        },
        {
            "course": "Empathy One",
            "scored_enrollments": 2,
            "avg_score_x10": 550,
            "min_score": 30,
            "max_score": 80,
            "below_60": 1,
            "at_least_80": 1,
            "passed": 1,
            "failed": 0,
        },
        {
            "course": "Billing One",
            "scored_enrollments": 4,
            "avg_score_x10": 687,
            "min_score": 50,
            "max_score": 90,
            "below_60": 1,
            "at_least_80": 1,
            "passed": 2,
            "failed": 1,
        },
        {
            "course": "Unbound Course",
            "scored_enrollments": 1,
            "avg_score_x10": 1000,
            "min_score": 100,
            "max_score": 100,
            "below_60": 0,
            "at_least_80": 1,
            "passed": 1,
            "failed": 0,
        },
    ]


def test_certification_expiry_and_coverage_exact(store, seeder):
    billing = skill(store, seeder, "Billing", required=True)
    empathy = skill(store, seeder, "Empathy", required=True)
    chat = skill(store, seeder, "Chat")
    old = skill(store, seeder, "Old Skill", required=True, target="retired")
    ada, ben, cid, dee, eli = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee", "Eli"))
    agent_skill(store, seeder, ada, billing, 3, "2026-01-01", "2026-06-15")
    agent_skill(store, seeder, ben, billing, 5, "2025-01-01", "2026-03-01")
    agent_skill(store, seeder, cid, billing, 2, None, "2025-12-31")
    agent_skill(store, seeder, dee, billing, 4, "2026-02-01", None)
    agent_skill(store, seeder, eli, empathy, 1, None, "2026-06-30")  # window edge
    agent_skill(store, seeder, ada, empathy, 4, "2026-01-05", "2027-01-01")
    agent_skill(store, seeder, ben, chat, 2, "2026-01-01", "2026-04-01")
    agent_skill(store, seeder, cid, old, 3, "2026-01-01", "2026-05-01")
    agent_skill(store, seeder, dee, empathy, 5, "2025-01-01", "2026-02-01", "expired")
    expiry = rows(
        store, "certification_expiry_risk", from_date="2026-01-01", until_date="2026-06-30"
    )
    assert expiry["alerts"] == 4
    assert expiry["rows"] == [
        {
            "skill": "Billing",
            "active_holders": 4,
            "expiring": 2,
            "already_expired": 1,
            "no_expiry": 1,
            "earliest_expiry": "2025-12-31",
            "avg_level_x10": 35,
        },
        {
            "skill": "Chat",
            "active_holders": 1,
            "expiring": 1,
            "already_expired": 0,
            "no_expiry": 0,
            "earliest_expiry": "2026-04-01",
            "avg_level_x10": 20,
        },
        {
            "skill": "Old Skill",
            "active_holders": 1,
            "expiring": 1,
            "already_expired": 0,
            "no_expiry": 0,
            "earliest_expiry": "2026-05-01",
            "avg_level_x10": 30,
        },
        {
            "skill": "Empathy",
            "active_holders": 2,
            "expiring": 1,
            "already_expired": 0,
            "no_expiry": 0,
            "earliest_expiry": "2026-06-30",
            "avg_level_x10": 25,
        },
    ]
    coverage = rows(store, "certification_coverage_by_skill")
    assert coverage["alerts"] == 2
    assert coverage["rows"] == [
        {
            "skill": "Billing",
            "holders": 4,
            "certified": 3,
            "missing_certification": 1,
            "avg_level_x10": 35,
            "highest_level": 5,
        },
        {
            "skill": "Empathy",
            "holders": 2,
            "certified": 1,
            "missing_certification": 1,
            "avg_level_x10": 25,
            "highest_level": 4,
        },
    ]


def test_review_drift_and_reviewer_exact(store, seeder):
    ada, ben, cid, ruth, sam = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Ruth", "Sam"))
    review(store, seeder, ada, ruth, 2, "2026-01-01", "shared")
    review(store, seeder, ada, sam, 4, "2026-02-01", "acknowledged")
    review(store, seeder, ada, ruth, 5, "2026-03-01", "closed")
    review(store, seeder, ben, sam, 5, "2026-01-01", "shared")
    review(store, seeder, ben, ruth, 3, "2026-02-01", "shared")
    review(store, seeder, ben, ruth, 1, "2026-03-01", "draft")  # excluded
    review(store, seeder, cid, ruth, 4, "2026-01-01", "shared")
    review(store, seeder, cid, ruth, 1, "2026-02-01", "shared")
    drift = rows(store, "review_rating_drift_by_agent")
    assert drift["alerts"] == 0
    assert drift["rows"] == [
        {
            "agent": "Cid",
            "reviews": 2,
            "earliest_rating": 4,
            "latest_rating": 1,
            "drift": -3,
            "avg_rating_x10": 25,
        },
        {
            "agent": "Ben",
            "reviews": 2,
            "earliest_rating": 5,
            "latest_rating": 3,
            "drift": -2,
            "avg_rating_x10": 40,
        },
        {
            "agent": "Ada",
            "reviews": 3,
            "earliest_rating": 2,
            "latest_rating": 5,
            "drift": 3,
            "avg_rating_x10": 36,
        },
    ]
    reviewer = rows(store, "review_ratings_by_reviewer")
    assert reviewer["alerts"] == 1
    assert reviewer["rows"] == [
        {
            "reviewer": "Sam",
            "reviews": 2,
            "agents": 2,
            "avg_rating_x10": 45,
            "min_rating": 4,
            "max_rating": 5,
            "top_ratings": 1,
            "low_ratings": 0,
            "top_share_per_mille": 500,
        },
        {
            "reviewer": "Ruth",
            "reviews": 5,
            "agents": 3,
            "avg_rating_x10": 30,
            "min_rating": 1,
            "max_rating": 5,
            "top_ratings": 1,
            "low_ratings": 2,
            "top_share_per_mille": 200,
        },
    ]


def test_survey_vs_qa_gap_exact(store, seeder):
    eve = agent(seeder, "Eve")
    ada, ben, cid, dee, eli = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee", "Eli"))
    qa(store, seeder, ada, eve, 80)
    qa(store, seeder, ada, eve, 90)
    qa(store, seeder, ben, eve, 50)
    qa(store, seeder, ben, eve, 60)
    qa(store, seeder, cid, eve, 100)  # no survey: excluded
    qa(store, seeder, eli, eve, 70)
    for who, score in [(ada, 5), (ada, 4), (ben, 5), (ben, 5), (ben, 4), (dee, 1), (eli, 2)]:
        seeder.seed("survey_response", agent=who["id"], score=score)
    result = rows(store, "survey_vs_qa_gap_by_agent")
    assert result["alerts"] == 1
    assert result["rows"] == [
        {
            "agent": "Ben",
            "qa_evaluations": 2,
            "qa_avg_x10": 550,
            "surveys": 3,
            "survey_pct_x10": 933,
            "gap_x10": 383,
        },
        {
            "agent": "Ada",
            "qa_evaluations": 2,
            "qa_avg_x10": 850,
            "surveys": 2,
            "survey_pct_x10": 900,
            "gap_x10": 50,
        },
        {
            "agent": "Eli",
            "qa_evaluations": 1,
            "qa_avg_x10": 700,
            "surveys": 1,
            "survey_pct_x10": 400,
            "gap_x10": -300,
        },
    ]


def test_qa_call_coverage_exact(store, seeder):
    eve = agent(seeder, "Eve")
    ada, ben, cid, dee = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee"))

    def completed_call(who):
        rec = seeder.seed("call", agent=who["id"])
        return walk(store, "call", rec, "completed")

    ada_calls = [completed_call(ada) for _ in range(4)]
    qa(store, seeder, ada, eve, 90, "final", call=ada_calls[0])
    qa(store, seeder, ada, eve, 80, "final", call=ada_calls[1])
    qa(store, seeder, ada, eve, 70, "calibrated", call=ada_calls[2])
    qa(store, seeder, ada, eve, 60, "draft", call=ada_calls[3])  # not counted
    ben_calls = [completed_call(ben) for _ in range(2)]
    qa(store, seeder, ben, eve, 85, "final", call=ben_calls[0])
    qa(store, seeder, ben, eve, 75, "final", call=ben_calls[0])  # same call twice
    for _ in range(5):
        completed_call(cid)
    walk(
        store,
        "call",
        seeder.seed("call", agent=dee["id"], talk_seconds=0, wrapup_seconds=0),
        "abandoned",
    )
    result = rows(store, "qa_call_coverage_by_agent")
    assert result["alerts"] == 1
    assert result["rows"] == [
        {
            "agent": "Cid",
            "completed_calls": 5,
            "evaluated_calls": 0,
            "coverage_per_mille": 0,
            "unevaluated_calls": 5,
        },
        {
            "agent": "Ben",
            "completed_calls": 2,
            "evaluated_calls": 1,
            "coverage_per_mille": 500,
            "unevaluated_calls": 1,
        },
        {
            "agent": "Ada",
            "completed_calls": 4,
            "evaluated_calls": 3,
            "coverage_per_mille": 750,
            "unevaluated_calls": 1,
        },
    ]


def test_dispute_qa_with_reason_exact_and_refusals(store, seeder):
    ada, eve = agent(seeder, "Ada"), agent(seeder, "Eve")
    submitted = qa(store, seeder, ada, eve, 79, "submitted")
    result = act(
        store, "dispute_qa_with_reason", evaluation=submitted["code"], reason="call audio cut out"
    )
    assert result == {"evaluation": submitted["code"], "score": 79, "status": "disputed"}
    assert status_of(store, "qa_evaluation", submitted["code"]) == "disputed"
    calibrated = qa(store, seeder, ada, eve, 60, "calibrated")
    result = act(
        store, "dispute_qa_with_reason", evaluation=calibrated["code"], reason="wrong rubric used"
    )
    assert result["status"] == "disputed" and result["score"] == 60
    short = qa(store, seeder, ada, eve, 50, "submitted")
    refused(
        "dispute_reason_short",
        act,
        store,
        "dispute_qa_with_reason",
        evaluation=short["code"],
        reason="  nope  ",
    )
    assert status_of(store, "qa_evaluation", short["code"]) == "submitted"
    passing = qa(store, seeder, ada, eve, 80, "calibrated")  # pass mark boundary
    refused(
        "qa_dispute_not_needed",
        act,
        store,
        "dispute_qa_with_reason",
        evaluation=passing["code"],
        reason="still unhappy here",
    )
    assert status_of(store, "qa_evaluation", passing["code"]) == "calibrated"
    for target in ("draft", "final", "disputed"):
        other = qa(store, seeder, ada, eve, 50, target)
        refused(
            "qa_not_disputable",
            act,
            store,
            "dispute_qa_with_reason",
            evaluation=other["code"],
            reason="please look again",
        )
        assert status_of(store, "qa_evaluation", other["code"]) == target


def test_complete_coaching_with_outcome_exact_and_refusals(store, seeder):
    ada, cara = agent(seeder, "Ada"), agent(seeder, "Cara")
    plain = coaching(store, seeder, ada, cara, "empathy")
    result = act(
        store,
        "complete_coaching_with_outcome",
        session=plain["code"],
        outcome="improved",
        completed_at="2026-01-15T11:00:00+00:00",
    )
    assert result == {"session": plain["code"], "outcome": "improved", "follow_up": None}
    done = records.get_record(store, "coaching_session", plain["code"])
    assert (done["status"], done["completed_at"]) == ("completed", "2026-01-15T11:00:00+00:00")
    follow = coaching(store, seeder, ada, cara, "billing")
    before = count_rows(store, "coaching_session")
    refused(
        "follow_up_required",
        act,
        store,
        "complete_coaching_with_outcome",
        session=follow["code"],
        outcome="needs_follow_up",
        completed_at="2026-01-15T11:00:00+00:00",
    )
    assert status_of(store, "coaching_session", follow["code"]) == "scheduled"
    assert count_rows(store, "coaching_session") == before
    result = act(
        store,
        "complete_coaching_with_outcome",
        session=follow["code"],
        outcome="needs_follow_up",
        completed_at="2026-01-15T11:00:00+00:00",
        follow_up_at="2026-01-22T10:00:00+00:00",
    )
    assert result["outcome"] == "needs_follow_up" and result["follow_up"].startswith("COA-")
    created = records.get_record(store, "coaching_session", result["follow_up"])
    assert (created["agent"], created["coach"], created["topic"], created["status"]) == (
        ada["id"],
        cara["id"],
        "billing follow-up",
        "scheduled",
    )
    assert created["scheduled_at"] == "2026-01-22T10:00:00+00:00"
    for outcome, code in [("great", "bad_coaching_outcome"), ("", "bad_coaching_outcome")]:
        other = coaching(store, seeder, ada, cara, "empathy")
        refused(
            code,
            act,
            store,
            "complete_coaching_with_outcome",
            session=other["code"],
            outcome=outcome,
            completed_at="2026-01-15T11:00:00+00:00",
        )
        kept = records.get_record(store, "coaching_session", other["code"])
        assert (kept["status"], kept["outcome"]) == ("scheduled", None)
    early = coaching(store, seeder, ada, cara, "empathy")
    refused(
        "coaching_time_order",
        act,
        store,
        "complete_coaching_with_outcome",
        session=early["code"],
        outcome="escalated",
        completed_at="2026-01-15T09:00:00+00:00",
    )
    assert status_of(store, "coaching_session", early["code"]) == "scheduled"
    for target in ("completed", "missed", "cancelled"):
        other = coaching(store, seeder, ada, cara, "empathy", target)
        refused(
            "coaching_not_scheduled",
            act,
            store,
            "complete_coaching_with_outcome",
            session=other["code"],
            outcome="no_change",
            completed_at="2026-01-15T11:00:00+00:00",
        )
        assert status_of(store, "coaching_session", other["code"]) == target


def test_pass_enrollment_score_guard_exact_and_refusals(store, seeder):
    ada, ben, cid, dee = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee"))
    running = course(store, seeder, "Running Course", target="running")
    attending = enrol(store, seeder, running, ada, "attending")
    refused(
        "pass_score_too_low",
        act,
        store,
        "pass_enrollment_score_guard",
        enrollment=attending["code"],
        score=59,
    )
    kept = records.get_record(store, "training_enrollment", attending["code"])
    assert (kept["status"], kept["score"]) == ("attending", None)
    result = act(store, "pass_enrollment_score_guard", enrollment=attending["code"], score=60)
    assert result == {"enrollment": attending["code"], "score": 60, "course": running["code"]}
    assert status_of(store, "training_enrollment", attending["code"]) == "passed"
    enrolled = enrol(store, seeder, running, ben, "enrolled")
    refused(
        "enrollment_not_attending",
        act,
        store,
        "pass_enrollment_score_guard",
        enrollment=enrolled["code"],
        score=90,
    )
    assert status_of(store, "training_enrollment", enrolled["code"]) == "enrolled"
    for target, who in [("draft", cid), ("completed", dee)]:
        settled = course(store, seeder, f"Course {target}", target=target)
        seat = enrol(store, seeder, settled, who, "attending")
        refused(
            "course_not_running",
            act,
            store,
            "pass_enrollment_score_guard",
            enrollment=seat["code"],
            score=90,
        )
        kept = records.get_record(store, "training_enrollment", seat["code"])
        assert (kept["status"], kept["score"]) == ("attending", None)


def test_schedule_coaching_for_low_qa_exact_and_refusals(store, seeder):
    eve, cara = agent(seeder, "Eve"), agent(seeder, "Cara")
    ada, ben, cid, dee = (agent(seeder, n) for n in ("Ada", "Ben", "Cid", "Dee"))
    qa(store, seeder, ada, eve, 50)
    qa(store, seeder, ada, eve, 60)
    result = act(
        store,
        "schedule_coaching_for_low_qa",
        agent=ada["code"],
        coach=cara["code"],
        topic="empathy",
        scheduled_at="2026-02-01T09:00:00+00:00",
    )
    assert result["agent"] == ada["code"] and result["session"].startswith("COA-")
    assert (result["evaluations"], result["avg_score_x10"]) == (2, 550)
    created = records.get_record(store, "coaching_session", result["session"])
    assert (created["agent"], created["coach"], created["topic"], created["status"]) == (
        ada["id"],
        cara["id"],
        "empathy",
        "scheduled",
    )
    before = count_rows(store, "coaching_session")
    refused(
        "coaching_already_scheduled",
        act,
        store,
        "schedule_coaching_for_low_qa",
        agent=ada["code"],
        coach=cara["code"],
        topic="billing",
        scheduled_at="2026-02-02T09:00:00+00:00",
    )
    assert count_rows(store, "coaching_session") == before
    qa(store, seeder, ben, eve, 70)
    qa(store, seeder, ben, eve, 70)  # exactly 70: not low
    qa(store, seeder, cid, eve, 30)  # one evaluation only
    qa(store, seeder, dee, eve, 30, "calibrated")
    qa(store, seeder, dee, eve, 40, "calibrated")  # calibrated never counts
    for who in (ben, cid, dee):
        refused(
            "low_qa_not_established",
            act,
            store,
            "schedule_coaching_for_low_qa",
            agent=who["code"],
            coach=cara["code"],
            topic="empathy",
            scheduled_at="2026-02-01T09:00:00+00:00",
        )
    assert count_rows(store, "coaching_session") == before
    refused(
        "low_qa_coaching_parties",
        act,
        store,
        "schedule_coaching_for_low_qa",
        agent=ada["code"],
        coach=ada["code"],
        topic="empathy",
        scheduled_at="2026-02-01T09:00:00+00:00",
    )
    assert count_rows(store, "coaching_session") == before


def test_close_review_acknowledged_exact_and_refusals(store, seeder):
    ada, ben, ruth, eve = (agent(seeder, n) for n in ("Ada", "Ben", "Ruth", "Eve"))
    ready = review(store, seeder, ada, ruth, 4, "2026-01-01", "acknowledged")
    result = act(store, "close_review_acknowledged", review=ready["code"])
    assert result == {"review": ready["code"], "rating": 4, "status": "closed"}
    assert status_of(store, "performance_review", ready["code"]) == "closed"
    for target in ("draft", "shared", "closed"):
        other = review(store, seeder, ada, ruth, 3, "2026-02-01", target)
        refused(
            "review_not_acknowledged", act, store, "close_review_acknowledged", review=other["code"]
        )
        assert status_of(store, "performance_review", other["code"]) == target
    blocked = review(store, seeder, ben, ruth, 2, "2026-01-01", "acknowledged")
    dispute = qa(store, seeder, ben, eve, 45, "disputed")
    refused(
        "review_blocked_by_dispute", act, store, "close_review_acknowledged", review=blocked["code"]
    )
    assert status_of(store, "performance_review", blocked["code"]) == "acknowledged"
    records.transition_record(store, "qa_evaluation", dispute["code"], "calibrated", ACTOR)
    result = act(store, "close_review_acknowledged", review=blocked["code"])
    assert result == {"review": blocked["code"], "rating": 2, "status": "closed"}
