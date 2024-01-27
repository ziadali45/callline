"""Validators for interactions, quality, campaigns, and telephony."""

from __future__ import annotations

from callline import clock
from callline.validators import ValidatorContext, validator


@validator("call_timing")
def _call_timing(ctx: ValidatorContext) -> None:
    status = ctx.get("status")
    talk = int(ctx.get("talk_seconds") or 0)
    if status == "abandoned" and talk:
        ctx.refuse("call_timing", "an abandoned call cannot have talk time")
    if status == "completed" and not talk:
        ctx.refuse("call_timing", "a completed call needs talk time")


@validator("callback_attempts")
def _callback_attempts(ctx: ValidatorContext) -> None:
    if int(ctx.get("attempts") or 0) > 5:
        ctx.refuse("callback_attempts", "callbacks stop after five attempts")


@validator("ticket_due")
def _ticket_due(ctx: ValidatorContext) -> None:
    opened, due = ctx.get("opened_at"), ctx.get("due_at")
    if opened and due and str(due) < str(opened):
        ctx.refuse("ticket_due", "ticket due time is before it opened")


@validator("qa_parties")
def _qa_parties(ctx: ValidatorContext) -> None:
    if ctx.get("agent") == ctx.get("evaluator"):
        ctx.refuse("qa_parties", "an agent cannot evaluate their own call")


@validator("coaching_parties")
def _coaching_parties(ctx: ValidatorContext) -> None:
    if ctx.get("agent") == ctx.get("coach"):
        ctx.refuse("coaching_parties", "coaching needs a different coach")
    scheduled, completed = ctx.get("scheduled_at"), ctx.get("completed_at")
    if scheduled and completed and str(completed) < str(scheduled):
        ctx.refuse("coaching_parties", "coaching completed before it was scheduled")


@validator("course_capacity")
def _course_capacity(ctx: ValidatorContext) -> None:
    course = ctx.fetch("training_course", ctx.get("course"))
    if course is None or ctx.get("status") == "dropped":
        return
    enrolled = ctx.tally(
        "SELECT COUNT(*) FROM training_enrollment "
        "WHERE course = ? AND status IN ('enrolled','attending') AND id IS NOT ?",
        (course["id"], ctx.values.get("id")),
    )
    if enrolled + 1 > int(course["capacity"]):
        ctx.refuse("course_capacity", f"course {course['code']} is full")


@validator("lead_attempts")
def _lead_attempts(ctx: ValidatorContext) -> None:
    if int(ctx.get("attempts") or 0) > 6:
        ctx.refuse("lead_attempts", "leads are exhausted after six attempts")


@validator("extension_owner")
def _extension_owner(ctx: ValidatorContext) -> None:
    if ctx.get("agent") and ctx.get("queue"):
        ctx.refuse("extension_owner", "an extension belongs to an agent or a queue, not both")
    if ctx.get("status") == "assigned" and not (ctx.get("agent") or ctx.get("queue")):
        ctx.refuse("extension_owner", "an assigned extension needs an owner")


@validator("recording_retention")
def _recording_retention(ctx: ValidatorContext) -> None:
    recorded, until = ctx.get("recorded_at"), ctx.get("retention_until")
    if recorded and until:
        stamp = clock.parse_stamp(str(recorded))
        day = clock.parse_date(str(until))
        if stamp and day and day < stamp.date():
            ctx.refuse("recording_retention", "retention ends before the recording was made")
    if ctx.get("status") == "deleted" and ctx.existing and ctx.existing["status"] == "legal_hold":
        ctx.refuse("recording_retention", "a recording on legal hold cannot be deleted")


@validator("staffing_gap")
def _staffing_gap(ctx: ValidatorContext) -> None:
    required = int(ctx.get("required_agents") or 0)
    planned = int(ctx.get("planned_agents") or 0)
    shrinkage = int(ctx.get("shrinkage_pct") or 0)
    # Planned headcount must cover required seats after shrinkage.
    effective = planned * (100 - shrinkage) // 100
    if ctx.get("status") in ("approved", "executed") and effective < required:
        ctx.refuse(
            "staffing_gap",
            f"planned {planned} at {shrinkage}% shrinkage covers {effective}, need {required}",
        )


@validator("break_limit")
def _break_limit(ctx: ValidatorContext) -> None:
    aux = ctx.fetch("aux_code", ctx.get("aux_code"))
    if aux and int(ctx.get("minutes") or 0) > int(aux["max_minutes"]):
        ctx.refuse("break_limit", f"break exceeds the {aux['max_minutes']}-minute aux limit")


@validator("snapshot_math")
def _snapshot_math(ctx: ValidatorContext) -> None:
    offered = int(ctx.get("offered") or 0)
    answered = int(ctx.get("answered") or 0)
    abandoned = int(ctx.get("abandoned") or 0)
    if answered + abandoned > offered:
        ctx.refuse("snapshot_math", "answered plus abandoned exceeds offered contacts")


@validator("timesheet_hours")
def _timesheet_hours(ctx: ValidatorContext) -> None:
    regular = int(ctx.get("regular_hours") or 0)
    overtime = int(ctx.get("overtime_hours") or 0)
    if regular + overtime > 24 * 31:
        ctx.refuse("timesheet_hours", "timesheet hours exceed the days in a month")
