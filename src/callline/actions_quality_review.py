"""Quality review actions: QA finalisation and course archiving.

Finalisation requires a calibrated evaluation at or above the pass
mark; archiving refuses while enrolments are still attending.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import pct, ref, text


@action(
    "finalise_qa_review_guard",
    "quality",
    "Finalise a calibrated QA evaluation at or above the pass mark",
    ref("qa_evaluation", "qa_evaluation"),
    pct("pass_mark_pct"),
    text("reason"),
)
def finalise_qa_review_guard(ctx: ActionContext) -> dict[str, Any]:
    evaluation = ctx.record("qa_evaluation", ctx.param("qa_evaluation"))
    reason = ctx.reason("qa_finalise_reason_short")
    ctx.require_status(
        evaluation,
        ("calibrated",),
        "qa_not_calibrated",
        "only a calibrated evaluation can be finalised",
    )
    ctx.require(
        int(evaluation["score"]) >= int(ctx.param("pass_mark_pct")),
        "qa_below_pass_mark",
        "evaluation score is below the pass mark",
    )
    done = ctx.move("qa_evaluation", evaluation["id"], "final", reason)
    return ctx.result_of(done, "qa_evaluation", "status", "score")


@action(
    "archive_course_review_guard",
    "quality",
    "Archive a completed course with no attending enrolments",
    ref("training_course", "training_course"),
    text("reason"),
)
def archive_course_review_guard(ctx: ActionContext) -> dict[str, Any]:
    course = ctx.record("training_course", ctx.param("training_course"))
    reason = ctx.reason("course_archive_reason_short")
    ctx.require_status(
        course,
        ("completed",),
        "course_not_completed",
        "only a completed course can be archived",
    )
    attending = ctx.tally(
        "SELECT COUNT(*) FROM training_enrollment WHERE course = ? AND status = 'attending'",
        (course["id"],),
    )
    ctx.require(attending == 0, "course_attending_open", "course still has attending agents")
    passed = ctx.tally(
        "SELECT COUNT(*) FROM training_enrollment WHERE course = ? AND status = 'passed'",
        (course["id"],),
    )
    done = ctx.move("training_course", course["id"], "archived", reason)
    return ctx.result_of(done, "training_course", "status", passed_enrollments=passed)
