"""Quality insight actions with cross-entity guards.

Criterion activation checks category weight, coaching cancellation
stays ahead of the session, course completion checks enrollments,
and review sharing checks the period. Refusals write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "activate_qa_criterion_guard",
    "quality",
    "Activate a draft QA criterion within category weight",
    ref("criterion", "qa_criterion"),
    text("reason"),
)
def activate_qa_criterion_guard(ctx: ActionContext) -> dict[str, Any]:
    criterion = ctx.record("qa_criterion", ctx.param("criterion"))
    reason = ctx.reason("criterion_reason_short", "activation reason is too short")
    ctx.require_status(
        criterion, ("draft",), "criterion_not_draft", "only a draft criterion activates"
    )
    active_weight = ctx.tally(
        "SELECT COALESCE(SUM(weight), 0) FROM qa_criterion "
        "WHERE category = ? AND status = 'active'",
        (criterion["category"],),
    )
    ctx.require(
        active_weight + int(criterion["weight"]) <= 100,
        "criterion_weight_excess",
        "category active weight would exceed 100",
    )
    done = ctx.move("qa_criterion", criterion["id"], "active", reason)
    return ctx.result_of(
        done,
        "criterion",
        "name",
        "category",
        "weight",
        "status",
        category_active_weight=active_weight + int(done["weight"]),
    )


@action(
    "cancel_coaching_guard",
    "quality",
    "Cancel a scheduled coaching session ahead of time",
    ref("session", "coaching_session"),
    date_f("as_of"),
    text("reason"),
)
def cancel_coaching_guard(ctx: ActionContext) -> dict[str, Any]:
    session = ctx.record("coaching_session", ctx.param("session"))
    reason = ctx.reason("coaching_reason_short", "cancellation reason is too short")
    ctx.require_status(
        session, ("scheduled",), "coaching_not_scheduled", "only a scheduled session cancels"
    )
    ctx.require(
        str(session["scheduled_at"])[:10] >= str(ctx.param("as_of")),
        "coaching_in_past",
        "coaching session is in the past",
    )
    agent = ctx.record("agent", session["agent"])
    coach = ctx.record("agent", session["coach"])
    done = ctx.move("coaching_session", session["id"], "cancelled", reason)
    return ctx.result_of(
        done,
        "session",
        "topic",
        "status",
        agent=agent["code"],
        coach=coach["code"],
    )


@action(
    "complete_training_course_guard",
    "quality",
    "Complete a running training course with no active enrollments",
    ref("course", "training_course"),
    text("reason"),
)
def complete_training_course_guard(ctx: ActionContext) -> dict[str, Any]:
    course = ctx.record("training_course", ctx.param("course"))
    reason = ctx.reason("course_reason_short", "completion reason is too short")
    ctx.require_status(
        course, ("running",), "course_not_running", "only a running course completes"
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM training_enrollment WHERE course = ? "
        "AND status IN ('enrolled','attending')",
        (course["id"],),
        "course_has_active_enrollments",
        "course still has active enrollments",
    )
    passed = ctx.tally(
        "SELECT COUNT(*) FROM training_enrollment WHERE course = ? AND status = 'passed'",
        (course["id"],),
    )
    done = ctx.move("training_course", course["id"], "completed", reason)
    return ctx.result_of(done, "course", "name", "category", "status", passed=passed)


@action(
    "share_performance_review_guard",
    "quality",
    "Share a draft performance review after its period",
    ref("review", "performance_review"),
    date_f("as_of"),
    text("reason"),
)
def share_performance_review_guard(ctx: ActionContext) -> dict[str, Any]:
    review = ctx.record("performance_review", ctx.param("review"))
    reason = ctx.reason("review_reason_short", "sharing reason is too short")
    ctx.require_status(review, ("draft",), "review_not_draft", "only a draft review shares")
    ctx.require(
        str(ctx.param("as_of")) >= str(review["period_end"]),
        "review_period_open",
        "review period has not ended",
    )
    agent = ctx.record("agent", review["agent"])
    reviewer = ctx.record("agent", review["reviewer"])
    ctx.require(
        agent["id"] != reviewer["id"],
        "review_self_review",
        "agent cannot review themselves",
    )
    done = ctx.move("performance_review", review["id"], "shared", reason)
    return ctx.result_of(
        done,
        "review",
        "rating",
        "status",
        agent=agent["code"],
        reviewer=reviewer["code"],
    )
