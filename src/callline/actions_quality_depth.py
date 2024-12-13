"""Quality depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "retire_qa_criterion_guard",
    "quality",
    "Retire an active QA criterion",
    ref("criterion", "qa_criterion"),
    text("reason"),
)
def retire_qa_criterion_guard(ctx: ActionContext) -> dict[str, Any]:
    criterion = ctx.record("qa_criterion", ctx.param("criterion"))
    reason = ctx.reason("retire_reason_short", "retire reason is too short")
    ctx.require_status(criterion, ("active",), "criterion_not_active", "only active retires")
    done = ctx.move("qa_criterion", criterion["id"], "retired", reason)
    return ctx.result_of(done, "criterion", "name", "category", "status")


@action(
    "submit_qa_guard",
    "quality",
    "Submit a draft QA evaluation",
    ref("evaluation", "qa_evaluation"),
    text("reason"),
)
def submit_qa_guard(ctx: ActionContext) -> dict[str, Any]:
    evaluation = ctx.record("qa_evaluation", ctx.param("evaluation"))
    reason = ctx.reason("submit_reason_short", "submit reason is too short")
    ctx.require_status(evaluation, ("draft",), "qa_not_draft", "only draft submits")
    done = ctx.move("qa_evaluation", evaluation["id"], "submitted", reason)
    return ctx.result_of(done, "evaluation", "score", "status")


@action(
    "open_training_course_guard",
    "quality",
    "Open a draft training course",
    ref("course", "training_course"),
    text("reason"),
)
def open_training_course_guard(ctx: ActionContext) -> dict[str, Any]:
    course = ctx.record("training_course", ctx.param("course"))
    reason = ctx.reason("open_reason_short", "open reason is too short")
    ctx.require_status(course, ("draft",), "course_not_draft", "only draft opens")
    ctx.require(int(course["capacity"]) > 0, "course_no_capacity", "course has no capacity")
    done = ctx.move("training_course", course["id"], "open", reason)
    return ctx.result_of(done, "course", "name", "category", "status")


@action(
    "share_review_guard",
    "quality",
    "Share a draft performance review",
    ref("review", "performance_review"),
    text("reason"),
)
def share_review_guard(ctx: ActionContext) -> dict[str, Any]:
    review = ctx.record("performance_review", ctx.param("review"))
    reason = ctx.reason("share_reason_short", "share reason is too short")
    ctx.require_status(review, ("draft",), "review_not_draft", "only draft shares")
    done = ctx.move("performance_review", review["id"], "shared", reason)
    return ctx.result_of(done, "review", "rating", "status")
