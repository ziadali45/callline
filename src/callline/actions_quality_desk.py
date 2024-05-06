"""Quality-desk actions with cross-entity guards.

Each action refuses with a stable code before writing when the wider
quality picture does not support the move, so a refused call leaves
every record untouched inside the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, count, ref, text

_COACHING_OUTCOMES = ("improved", "no_change", "escalated", "needs_follow_up")


@action(
    ActionSpec(
        "dispute_qa_with_reason",
        "quality",
        "Dispute a below-pass QA evaluation with a stated reason",
        "dispute_qa_with_reason",
        (ref("evaluation", "qa_evaluation"), text("reason")),
    )
)
def dispute_qa_with_reason(ctx: ActionContext) -> dict[str, Any]:
    evaluation = ctx.record("qa_evaluation", ctx.param("evaluation"))
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, "dispute_reason_short", "dispute reason is too short")
    ctx.require(
        evaluation["status"] in ("submitted", "calibrated"),
        "qa_not_disputable",
        "only a submitted or calibrated evaluation can be disputed",
    )
    ctx.require(
        int(evaluation["score"]) < 80,
        "qa_dispute_not_needed",
        "an evaluation at or above the pass mark cannot be disputed",
    )
    done = ctx.move("qa_evaluation", evaluation["id"], "disputed", reason)
    return {"evaluation": done["code"], "score": done["score"], "status": done["status"]}


@action(
    ActionSpec(
        "complete_coaching_with_outcome",
        "quality",
        "Complete coaching with a recognised outcome and any follow-up",
        "complete_coaching_with_outcome",
        (
            ref("session", "coaching_session"),
            text("outcome"),
            text("completed_at"),
            text("follow_up_at", required=False),
        ),
    )
)
def complete_coaching_with_outcome(ctx: ActionContext) -> dict[str, Any]:
    session = ctx.record("coaching_session", ctx.param("session"))
    outcome = str(ctx.param("outcome"))
    ctx.require(
        outcome in _COACHING_OUTCOMES,
        "bad_coaching_outcome",
        "coaching outcome is not recognised",
    )
    ctx.require(
        session["status"] == "scheduled",
        "coaching_not_scheduled",
        "only a scheduled coaching session can be completed",
    )
    ctx.require(
        str(ctx.param("completed_at")) >= str(session["scheduled_at"]),
        "coaching_time_order",
        "coaching cannot complete before it was scheduled",
    )
    follow_up_at = ctx.param("follow_up_at")
    ctx.require(
        outcome != "needs_follow_up" or bool(follow_up_at),
        "follow_up_required",
        "a needs-follow-up outcome needs a follow-up time",
    )
    ctx.update(
        "coaching_session",
        session["id"],
        {"outcome": outcome, "completed_at": ctx.param("completed_at")},
    )
    done = ctx.move("coaching_session", session["id"], "completed")
    follow_up = None
    if outcome == "needs_follow_up":
        created = ctx.create(
            "coaching_session",
            {
                "agent": session["agent"],
                "coach": session["coach"],
                "topic": f"{session['topic']} follow-up",
                "scheduled_at": follow_up_at,
            },
        )
        follow_up = created["code"]
    return {"session": done["code"], "outcome": done["outcome"], "follow_up": follow_up}


@action(
    ActionSpec(
        "pass_enrollment_score_guard",
        "quality",
        "Pass an attending enrollment only at or above the pass score",
        "pass_enrollment_score_guard",
        (ref("enrollment", "training_enrollment"), count("score", maximum=100)),
    )
)
def pass_enrollment_score_guard(ctx: ActionContext) -> dict[str, Any]:
    enrollment = ctx.record("training_enrollment", ctx.param("enrollment"))
    course = ctx.record("training_course", enrollment["course"])
    score = int(ctx.param("score"))
    ctx.require(
        enrollment["status"] == "attending",
        "enrollment_not_attending",
        "only an attending enrollment can be passed",
    )
    ctx.require(
        course["status"] in ("open", "running"),
        "course_not_running",
        "the course is not open or running",
    )
    ctx.require(score >= 60, "pass_score_too_low", "pass score is below 60")
    ctx.update("training_enrollment", enrollment["id"], {"score": score})
    done = ctx.move("training_enrollment", enrollment["id"], "passed")
    return {"enrollment": done["code"], "score": done["score"], "course": course["code"]}


@action(
    ActionSpec(
        "schedule_coaching_for_low_qa",
        "quality",
        "Schedule coaching when final QA averages below 70",
        "schedule_coaching_for_low_qa",
        (
            ref("agent", "agent"),
            ref("coach", "agent"),
            text("topic"),
            text("scheduled_at"),
        ),
    )
)
def schedule_coaching_for_low_qa(ctx: ActionContext) -> dict[str, Any]:
    agent = ctx.record("agent", ctx.param("agent"))
    coach = ctx.record("agent", ctx.param("coach"))
    ctx.require(
        agent["id"] != coach["id"],
        "low_qa_coaching_parties",
        "coaching needs a different coach",
    )
    evaluations = ctx.tally(
        "SELECT COUNT(*) FROM qa_evaluation WHERE agent = ? AND status = 'final'",
        (agent["id"],),
    )
    score_sum = ctx.tally(
        "SELECT COALESCE(SUM(score), 0) FROM qa_evaluation "
        "WHERE agent = ? AND status = 'final'",
        (agent["id"],),
    )
    ctx.require(
        evaluations >= 2 and score_sum < 70 * evaluations,
        "low_qa_not_established",
        "final QA does not average below 70 over at least two evaluations",
    )
    scheduled = ctx.tally(
        "SELECT COUNT(*) FROM coaching_session WHERE agent = ? AND status = 'scheduled'",
        (agent["id"],),
    )
    ctx.require(
        scheduled == 0,
        "coaching_already_scheduled",
        "the agent already has scheduled coaching",
    )
    created = ctx.create(
        "coaching_session",
        {
            "agent": agent["id"],
            "coach": coach["id"],
            "topic": ctx.param("topic"),
            "scheduled_at": ctx.param("scheduled_at"),
        },
    )
    return {
        "session": created["code"],
        "agent": agent["code"],
        "evaluations": evaluations,
        "avg_score_x10": score_sum * 10 // evaluations,
    }


@action(
    ActionSpec(
        "close_review_acknowledged",
        "quality",
        "Close an acknowledged review with no open QA dispute",
        "close_review_acknowledged",
        (ref("review", "performance_review"),),
    )
)
def close_review_acknowledged(ctx: ActionContext) -> dict[str, Any]:
    review = ctx.record("performance_review", ctx.param("review"))
    ctx.require(
        review["status"] == "acknowledged",
        "review_not_acknowledged",
        "only an acknowledged review can be closed",
    )
    disputes = ctx.tally(
        "SELECT COUNT(*) FROM qa_evaluation WHERE agent = ? AND status = 'disputed'",
        (review["agent"],),
    )
    ctx.require(
        disputes == 0,
        "review_blocked_by_dispute",
        "the agent has a disputed QA evaluation",
    )
    done = ctx.move("performance_review", review["id"], "closed")
    return {"review": done["code"], "rating": done["rating"], "status": done["status"]}
