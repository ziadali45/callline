"""Facilities review actions: workstation retirement, licence cancel.

Retirement requires maintenance status with no agent attached;
cancellation refuses while seats exceed the declared threshold.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import count, ref, text


@action(
    "retire_workstation_review_guard",
    "facilities",
    "Retire a maintenance workstation with no agent attached",
    ref("workstation", "workstation"),
    text("reason"),
)
def retire_workstation_review_guard(ctx: ActionContext) -> dict[str, Any]:
    workstation = ctx.record("workstation", ctx.param("workstation"))
    reason = ctx.reason("workstation_retire_reason_short")
    ctx.require_status(
        workstation,
        ("maintenance",),
        "workstation_not_maintenance",
        "only a maintenance workstation can retire",
    )
    ctx.require(
        workstation["agent"] is None,
        "workstation_agent_attached",
        "workstation still has an agent attached",
    )
    done = ctx.move("workstation", workstation["id"], "retired", reason)
    return ctx.result_of(done, "workstation", "status", "label")


@action(
    "cancel_licence_review_guard",
    "facilities",
    "Cancel a small software licence within the seat threshold",
    ref("software_license", "software_license"),
    count("max_seats", minimum=1),
    text("reason"),
)
def cancel_licence_review_guard(ctx: ActionContext) -> dict[str, Any]:
    licence = ctx.record("software_license", ctx.param("software_license"))
    reason = ctx.reason("licence_cancel_reason_short")
    ctx.require_status(
        licence,
        ("active", "expiring"),
        "licence_not_live",
        "only a live licence can be cancelled",
    )
    ctx.require(
        int(licence["seats"]) <= int(ctx.param("max_seats")),
        "licence_seats_above_threshold",
        "licence seats exceed the cancellation threshold",
    )
    done = (
        ctx.move("software_license", licence["id"], "cancelled", reason)
        if licence["status"] == "active"
        else ctx.move_through("software_license", licence, "expired", "cancelled", reason)
    )
    return ctx.result_of(done, "software_license", "status", "seats")
