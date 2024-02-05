"""Actions over people, scheduling, and quality."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, count, ref, text


@action(
    ActionSpec(
        "approve_leave",
        "scheduling",
        "Approve a leave request",
        "approve_leave",
        (ref("leave", "leave_request"),),
    )
)
def approve_leave(ctx: ActionContext) -> dict[str, Any]:
    leave = ctx.move("leave_request", ctx.param("leave"), "approved")
    return {"leave": leave["code"], "days": leave["days"]}


@action(
    ActionSpec(
        "reject_leave",
        "scheduling",
        "Reject a leave request",
        "reject_leave",
        (ref("leave", "leave_request"), text("reason")),
    )
)
def reject_leave(ctx: ActionContext) -> dict[str, Any]:
    leave = ctx.move("leave_request", ctx.param("leave"), "rejected", ctx.param("reason"))
    return {"leave": leave["code"]}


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
        "finalise_qa",
        "quality",
        "Finalise a calibrated QA evaluation",
        "finalise_qa",
        (ref("evaluation", "qa_evaluation"),),
    )
)
def finalise_qa(ctx: ActionContext) -> dict[str, Any]:
    evaluation = ctx.move("qa_evaluation", ctx.param("evaluation"), "final")
    return {"evaluation": evaluation["code"], "score": evaluation["score"]}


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
        "approve_overtime",
        "scheduling",
        "Approve an overtime request",
        "approve_overtime",
        (ref("request", "overtime_request"),),
    )
)
def approve_overtime(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.move("overtime_request", ctx.param("request"), "approved")
    return {"request": request["code"], "hours": request["hours"]}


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
