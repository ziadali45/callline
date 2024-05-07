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
from harness import ACTOR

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
    ("training_enrollment", "failed"): ("attending", "failed"),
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
