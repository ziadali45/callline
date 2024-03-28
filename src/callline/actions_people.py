"""Actions over people, scheduling, and quality."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action, simple_move
from callline.specs import ActionSpec, count, ref, text

simple_move(
    "approve_leave",
    "scheduling",
    "Approve a leave request",
    "leave_request",
    "approved",
    param="leave",
    result_fields=("days",),
)
simple_move(
    "reject_leave",
    "scheduling",
    "Reject a leave request",
    "leave_request",
    "rejected",
    param="leave",
    reason=True,
)
simple_move(
    "finalise_qa",
    "quality",
    "Finalise a calibrated QA evaluation",
    "qa_evaluation",
    "final",
    param="evaluation",
    result_fields=("score",),
)
simple_move(
    "approve_overtime",
    "scheduling",
    "Approve an overtime request",
    "overtime_request",
    "approved",
    param="request",
    result_fields=("hours",),
)


@action(
    ActionSpec(
        "approve_swap",
        "scheduling",
        "Approve a shift swap and reassign",
        "approve_swap",
        (ref("swap", "shift_swap"),),
    )
)
def approve_swap(ctx: ActionContext) -> dict[str, Any]:
    swap = ctx.record("shift_swap", ctx.param("swap"))
    shift = ctx.record("shift", swap["shift"])
    ctx.require(
        shift["agent"] == swap["requester"],
        "swap_stale",
        "shift no longer belongs to the requester",
    )
    ctx.update("shift", shift["id"], {"agent": swap["cover"]})
    ctx.move("shift_swap", swap["id"], "approved")
    done = ctx.move("shift_swap", swap["id"], "completed")
    return {"swap": done["code"], "shift": shift["code"], "cover": swap["cover"]}


@action(
    ActionSpec(
        "publish_roster",
        "people",
        "Publish planned roster entries for a date",
        "publish_roster",
        (text("work_date"),),
    )
)
def publish_roster(ctx: ActionContext) -> dict[str, Any]:
    rows = ctx.store.conn.execute(
        "SELECT id FROM roster_entry WHERE work_date = ? AND status = 'planned' ORDER BY id",
        (ctx.param("work_date"),),
    ).fetchall()
    published = [ctx.move("roster_entry", row["id"], "published")["code"] for row in rows]
    return {"work_date": ctx.param("work_date"), "published": published}


@action(
    ActionSpec(
        "complete_coaching",
        "quality",
        "Complete a coaching session",
        "complete_coaching",
        (ref("session", "coaching_session"), text("outcome"), text("completed_at")),
    )
)
def complete_coaching(ctx: ActionContext) -> dict[str, Any]:
    session = ctx.update(
        "coaching_session",
        ctx.param("session"),
        {"outcome": ctx.param("outcome"), "completed_at": ctx.param("completed_at")},
    )
    done = ctx.move("coaching_session", session["id"], "completed")
    return {"session": done["code"], "outcome": done["outcome"]}


@action(
    ActionSpec(
        "enrol_agent",
        "quality",
        "Enrol an agent on a training course",
        "enrol_agent",
        (ref("course", "training_course"), ref("agent", "agent"), text("enrolled_on")),
    )
)
def enrol_agent(ctx: ActionContext) -> dict[str, Any]:
    enrollment = ctx.create(
        "training_enrollment",
        {
            "course": ctx.param("course"),
            "agent": ctx.param("agent"),
            "enrolled_on": ctx.param("enrolled_on"),
        },
    )
    return {"enrollment": enrollment["code"]}


@action(
    ActionSpec(
        "record_absence",
        "scheduling",
        "Record and verify an absence",
        "record_absence",
        (ref("agent", "agent"), text("absence_date"), text("kind")),
    )
)
def record_absence(ctx: ActionContext) -> dict[str, Any]:
    absence = ctx.create(
        "absence",
        {
            "agent": ctx.param("agent"),
            "absence_date": ctx.param("absence_date"),
            "kind": ctx.param("kind"),
        },
    )
    verified = ctx.move("absence", absence["id"], "verified")
    return {"absence": verified["code"], "kind": verified["kind"]}


@action(
    ActionSpec(
        "move_agent_team",
        "people",
        "Move an agent to another team",
        "move_agent_team",
        (ref("agent", "agent"), ref("team", "team"), text("joined_on")),
    )
)
def move_agent_team(ctx: ActionContext) -> dict[str, Any]:
    rows = ctx.store.conn.execute(
        "SELECT id FROM team_member WHERE agent = ? AND status = 'active'",
        (ctx.param("agent"),),
    ).fetchall()
    for row in rows:
        ctx.move("team_member", row["id"], "left")
    member = ctx.create(
        "team_member",
        {
            "team": ctx.param("team"),
            "agent": ctx.param("agent"),
            "role": "agent",
            "joined_on": ctx.param("joined_on"),
        },
    )
    return {"member": member["code"], "left": len(rows)}


@action(
    ActionSpec(
        "certify_skill",
        "people",
        "Certify an agent skill at a level",
        "certify_skill",
        (
            ref("agent", "agent"),
            ref("skill", "skill"),
            count("level", minimum=1, maximum=5),
            text("certified_on"),
        ),
    )
)
def certify_skill(ctx: ActionContext) -> dict[str, Any]:
    row = ctx.store.conn.execute(
        "SELECT id FROM agent_skill WHERE agent = ? AND skill = ? AND status = 'active'",
        (ctx.param("agent"), ctx.param("skill")),
    ).fetchone()
    if row:
        updated = ctx.update(
            "agent_skill",
            row["id"],
            {"level": ctx.param("level"), "certified_on": ctx.param("certified_on")},
        )
        return {"agent_skill": updated["code"], "level": updated["level"]}
    created = ctx.create(
        "agent_skill",
        {
            "agent": ctx.param("agent"),
            "skill": ctx.param("skill"),
            "level": ctx.param("level"),
            "certified_on": ctx.param("certified_on"),
        },
    )
    return {"agent_skill": created["code"], "level": created["level"]}


simple_move("activate_agent", "people", "Move a training agent to active", "agent", "active")
simple_move("approve_script", "campaigns", "Approve a draft script", "script", "approved")
simple_move(
    "disable_extension", "telephony", "Disable an assigned extension", "extension", "disabled"
)
simple_move(
    "approve_timesheet", "finance", "Approve a submitted timesheet", "timesheet", "approved"
)
simple_move("activate_contract", "clients", "Activate a draft contract", "contract", "active")
simple_move(
    "ready_campaign_list",
    "campaigns",
    "Mark a campaign list ready",
    "campaign_list",
    "ready",
    param="list",
)
