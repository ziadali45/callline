"""Telephony desk actions with cross-entity guards.

Each handler checks the records around its target before moving
anything: a trunk decommissions only once suspended with no assigned
extensions left at its site, an extension lands only on an active
agent at a matching site, a live IVR flow retires only when its queue
keeps another live flow, and legal hold is placed and released only
from the statuses that allow it. Refusals carry stable codes and
leave every record untouched inside the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, ref, text


@action(ActionSpec(
    "decommission_trunk_guard", "telephony", "Decommission a suspended trunk",
    "decommission_trunk_guard", (ref("trunk", "trunk"), text("reason"))))
def decommission_trunk_guard(ctx: ActionContext) -> dict[str, Any]:
    trunk = ctx.record("trunk", ctx.param("trunk"))
    ctx.require_status(
        trunk,
        ("suspended",),
        "trunk_not_suspended",
        "only a suspended trunk can be decommissioned",
    )
    assigned = 0
    site_code = None
    if trunk["site"] is not None:
        assigned = ctx.tally(
            "SELECT COUNT(*) FROM extension WHERE site = ? AND status = 'assigned'",
            (trunk["site"],),
        )
        site_code = ctx.record("site", trunk["site"])["code"]
    ctx.require(
        assigned == 0,
        "trunk_site_extensions_assigned",
        f"{assigned} assigned extension(s) still sit at the trunk site",
    )
    done = ctx.move("trunk", trunk["id"], "decommissioned", str(ctx.param("reason")))
    return {
        "trunk": done["code"],
        "status": done["status"],
        "provider": done["provider"],
        "channels": done["channels"],
        "site": site_code,
    }


@action(ActionSpec(
    "assign_extension_site_check", "telephony", "Assign an extension at a matching site",
    "assign_extension_site_check", (ref("extension", "extension"), ref("agent", "agent"))))
def assign_extension_site_check(ctx: ActionContext) -> dict[str, Any]:
    extension = ctx.record("extension", ctx.param("extension"))
    agent = ctx.record("agent", ctx.param("agent"))
    ctx.require(
        extension["status"] != "disabled",
        "extension_disabled",
        "a disabled extension cannot be assigned",
    )
    ctx.require_status(
        agent, ("active",), "agent_not_active", "only an active agent can take an extension"
    )
    ctx.require(
        agent["site"] is not None,
        "agent_without_site",
        "the agent has no site to check the extension against",
    )
    ctx.require(
        extension["site"] is None or extension["site"] == agent["site"],
        "extension_site_mismatch",
        "the extension belongs to a different site than the agent",
    )
    updated = ctx.update(
        "extension",
        extension["id"],
        {"agent": agent["id"], "queue": None, "site": agent["site"]},
    )
    if updated["status"] == "available":
        updated = ctx.move("extension", updated["id"], "assigned")
    return {
        "extension": updated["code"],
        "number": updated["number"],
        "agent": agent["code"],
        "site": ctx.record("site", agent["site"])["code"],
        "status": updated["status"],
    }


@action(ActionSpec(
    "retire_ivr_flow_live_guard", "telephony", "Retire a live IVR flow",
    "retire_ivr_flow_live_guard", (ref("flow", "ivr_flow"), text("reason"))))
def retire_ivr_flow_live_guard(ctx: ActionContext) -> dict[str, Any]:
    flow = ctx.record("ivr_flow", ctx.param("flow"))
    ctx.require_status(
        flow, ("live",), "ivr_flow_not_live", "only a live IVR flow can be retired this way"
    )
    others = ctx.tally(
        "SELECT COUNT(*) FROM ivr_flow WHERE queue = ? AND status = 'live' AND id != ?",
        (flow["queue"], flow["id"]),
    )
    ctx.require(
        others > 0,
        "queue_left_without_live_flow",
        "retiring this flow would leave its queue with no live IVR flow",
    )
    done = ctx.move("ivr_flow", flow["id"], "retired", str(ctx.param("reason")))
    return {
        "flow": done["code"],
        "status": done["status"],
        "queue": ctx.record("queue", flow["queue"])["code"],
        "remaining_live_flows": others,
    }


@action(ActionSpec(
    "place_recording_legal_hold", "telephony", "Place a recording on legal hold",
    "place_recording_legal_hold", (ref("recording", "recording"), text("reason"))))
def place_recording_legal_hold(ctx: ActionContext) -> dict[str, Any]:
    recording = ctx.record("recording", ctx.param("recording"))
    ctx.require_status(
        recording,
        ("stored", "reviewed"),
        "recording_not_holdable",
        "only a stored or reviewed recording can go on legal hold",
    )
    previous = recording["status"]
    done = ctx.move("recording", recording["id"], "legal_hold", str(ctx.param("reason")))
    return {
        "recording": done["code"],
        "status": done["status"],
        "previous_status": previous,
        "retention_until": done["retention_until"],
    }


@action(ActionSpec(
    "release_recording_hold", "telephony", "Release a recording from legal hold",
    "release_recording_hold", (ref("recording", "recording"), text("reason"))))
def release_recording_hold(ctx: ActionContext) -> dict[str, Any]:
    recording = ctx.record("recording", ctx.param("recording"))
    ctx.require_status(
        recording,
        ("legal_hold",),
        "recording_not_on_hold",
        "only a recording on legal hold can be released",
    )
    done = ctx.move("recording", recording["id"], "reviewed", str(ctx.param("reason")))
    return {
        "recording": done["code"],
        "status": done["status"],
        "previous_status": "legal_hold",
        "retention_until": done["retention_until"],
    }
