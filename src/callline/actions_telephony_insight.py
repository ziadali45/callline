"""Telephony insight actions with cross-entity guards.

Trunk suspension checks the site is still live, extension release
keeps exactly one owner, IVR testing requires a usable node set, and
recording deletion waits for retention to lapse outside legal hold.
Refusals carry stable codes and leave records untouched.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "suspend_trunk_guard",
    "telephony",
    "Suspend an active trunk at a live site",
    ref("trunk", "trunk"),
    text("reason"),
)
def suspend_trunk_guard(ctx: ActionContext) -> dict[str, Any]:
    trunk = ctx.record("trunk", ctx.param("trunk"))
    reason = ctx.reason("trunk_reason_short", "suspension reason is too short")
    ctx.require_status(
        trunk, ("active",), "trunk_not_active", "only an active trunk can be suspended"
    )
    ctx.require(
        int(trunk["channels"]) > 0,
        "trunk_without_channels",
        "trunk has no channels to suspend",
    )
    site_code = None
    assigned = 0
    if trunk["site"] is not None:
        site = ctx.record("site", trunk["site"])
        ctx.require_status(site, ("active",), "trunk_site_not_active", "trunk site is not active")
        site_code = site["code"]
        assigned = ctx.tally(
            "SELECT COUNT(*) FROM extension WHERE site = ? AND status = 'assigned'",
            (trunk["site"],),
        )
    done = ctx.move("trunk", trunk["id"], "suspended", reason)
    return ctx.result_of(
        done,
        "trunk",
        "provider",
        "channels",
        "status",
        site=site_code,
        assigned_extensions=assigned,
    )


@action(
    "release_extension_guard",
    "telephony",
    "Release an assigned extension back to available",
    ref("extension", "extension"),
    text("reason"),
)
def release_extension_guard(ctx: ActionContext) -> dict[str, Any]:
    extension = ctx.record("extension", ctx.param("extension"))
    reason = ctx.reason("extension_reason_short", "release reason is too short")
    ctx.require_status(
        extension,
        ("assigned",),
        "extension_not_assigned",
        "only an assigned extension can be released",
    )
    owner_kind = "agent" if extension["agent"] is not None else "queue"
    ctx.require(
        (extension["agent"] is None) != (extension["queue"] is None),
        "extension_owner_ambiguous",
        "extension must have exactly one owner",
    )
    owner = ctx.record(owner_kind, extension[owner_kind])
    done = ctx.move("extension", extension["id"], "available", reason)
    return ctx.result_of(
        done,
        "extension",
        "number",
        "status",
        owner_kind=owner_kind,
        released_owner=owner["code"],
    )


@action(
    "start_ivr_testing_guard",
    "telephony",
    "Move a draft IVR flow into testing with usable nodes",
    ref("flow", "ivr_flow"),
    text("reason"),
)
def start_ivr_testing_guard(ctx: ActionContext) -> dict[str, Any]:
    flow = ctx.record("ivr_flow", ctx.param("flow"))
    reason = ctx.reason("ivr_reason_short", "testing reason is too short")
    ctx.require_status(
        flow, ("draft",), "ivr_flow_not_draft", "only a draft IVR flow enters testing"
    )
    queue = ctx.record("queue", flow["queue"])
    ctx.require_status(queue, ("active", "paused"), "ivr_queue_not_live", "IVR queue is not live")
    active_nodes = ctx.tally(
        "SELECT COUNT(*) FROM ivr_node WHERE flow = ? AND status = 'active'",
        (flow["id"],),
    )
    menu_nodes = ctx.tally(
        "SELECT COUNT(*) FROM ivr_node WHERE flow = ? AND status = 'active' "
        "AND kind = 'menu' AND digit IS NOT NULL AND digit != ''",
        (flow["id"],),
    )
    ctx.guards(
        (active_nodes > 0, "ivr_flow_without_nodes", "IVR flow has no active nodes"),
        (menu_nodes > 0, "ivr_flow_without_menu", "IVR flow has no active menu node"),
    )
    done = ctx.move("ivr_flow", flow["id"], "testing", reason)
    return ctx.result_of(
        done,
        "flow",
        "name",
        "version",
        "status",
        queue=queue["code"],
        active_nodes=active_nodes,
        menu_nodes=menu_nodes,
    )


@action(
    "delete_recording_guard",
    "telephony",
    "Delete a recording after retention lapses",
    ref("recording", "recording"),
    date_f("as_of"),
    text("reason"),
)
def delete_recording_guard(ctx: ActionContext) -> dict[str, Any]:
    recording = ctx.record("recording", ctx.param("recording"))
    reason = ctx.reason("recording_reason_short", "deletion reason is too short")
    ctx.require_status(
        recording,
        ("stored", "reviewed", "legal_hold"),
        "recording_not_deletable",
        "recording cannot be deleted from its current status",
    )
    ctx.require(
        recording["status"] != "legal_hold",
        "recording_on_legal_hold",
        "a recording on legal hold cannot be deleted",
    )
    days_past_retention = ctx.age_days(ctx.param("as_of"), recording["retention_until"])
    ctx.require(
        days_past_retention >= 0,
        "recording_retention_active",
        "recording retention has not lapsed",
    )
    call = ctx.record("call", recording["call"])
    done = ctx.move_through("recording", recording, "reviewed", "deleted", reason)
    return ctx.result_of(
        done,
        "recording",
        "status",
        "duration_seconds",
        call=call["code"],
        days_past_retention=days_past_retention,
    )
