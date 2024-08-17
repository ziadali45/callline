"""Estate-desk actions: stable-code refusals before any write.

Each handler checks the records around its target first: a seat only
takes an active agent from its own site who holds no other seat, a
headset only retires unheld after two years, a licence renews as a
successor inside its expiry window, an order only receives against an
active vendor, and a site only closes once its seats are retired and
its people have left. Refusals leave every record untouched inside
the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.clock import parse_date
from callline.specs import ref, text


def _reason(ctx: ActionContext, code: str, message: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, message)
    return reason


@action(
    "assign_workstation_guard",
    "facilities",
    "Assign an available workstation to an unseated active agent",
    ref("workstation", "workstation"),
    ref("agent", "agent"),
    text("reason"),
)
def assign_workstation_guard(ctx: ActionContext) -> dict[str, Any]:
    seat = ctx.record("workstation", ctx.param("workstation"))
    agent = ctx.record("agent", ctx.param("agent"))
    reason = _reason(ctx, "workstation_reason_short", "assignment reason is too short")
    ctx.require_status(
        seat, ("available",), "workstation_not_available", "only an available seat assigns"
    )
    ctx.require_status(agent, ("active",), "agent_not_active", "only an active agent takes a seat")
    ctx.require(
        agent["site"] is None or agent["site"] == seat["site"],
        "agent_site_mismatch",
        "agent belongs to a different site than the workstation",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM workstation WHERE agent = ? AND status = 'assigned'",
        (agent["id"],),
        "agent_already_seated",
        "agent already holds an assigned workstation",
    )
    ctx.update("workstation", seat["id"], {"agent": agent["id"]})
    done = ctx.move("workstation", seat["id"], "assigned", reason)
    site = ctx.record("site", seat["site"])
    return {
        "workstation": done["code"],
        "label": done["label"],
        "site": site["code"],
        "agent": agent["code"],
        "status": done["status"],
    }


@action(
    "retire_headset_guard",
    "facilities",
    "Retire an unheld headset aged at least two years",
    ref("headset", "headset_asset"),
    text("as_of"),
    text("reason"),
)
def retire_headset_guard(ctx: ActionContext) -> dict[str, Any]:
    headset = ctx.record("headset_asset", ctx.param("headset"))
    reason = _reason(ctx, "headset_reason_short", "retirement reason is too short")
    ctx.require_status(
        headset,
        ("in_stock", "repair"),
        "headset_not_retireable",
        "only an in-stock or repair headset retires",
    )
    ctx.require(
        headset["agent"] is None,
        "headset_still_assigned",
        "headset is still assigned to an agent",
    )
    as_of = parse_date(str(ctx.param("as_of")))
    purchased = parse_date(str(headset["purchased_on"]))
    if as_of is None or purchased is None:
        ctx.refuse("headset_bad_date", "retirement dates must be ISO calendar dates")
        raise AssertionError("unreachable")  # ctx.refuse always raises
    age_days = (as_of - purchased).days
    ctx.require(age_days >= 730, "headset_too_new_to_retire", "headset is under two years old")
    done = ctx.move_through("headset_asset", headset, "repair", "retired", reason)
    return {
        "headset": done["code"],
        "serial": done["serial"],
        "model": done["model"],
        "status": done["status"],
        "age_days": age_days,
        "cost_cents": done["cost"],
    }
