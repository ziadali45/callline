"""Telephony depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "activate_trunk_guard",
    "telephony",
    "Activate a provisioning trunk",
    ref("trunk", "trunk"),
    text("reason"),
)
def activate_trunk_guard(ctx: ActionContext) -> dict[str, Any]:
    trunk = ctx.record("trunk", ctx.param("trunk"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(
        trunk, ("provisioning", "suspended"), "trunk_not_ready", "trunk is not ready"
    )
    ctx.require(int(trunk["channels"]) > 0, "trunk_no_channels", "trunk has no channels")
    done = ctx.move("trunk", trunk["id"], "active", reason)
    return ctx.result_of(done, "trunk", "name", "provider", "status", channels=done["channels"])


@action(
    "disable_extension_guard",
    "telephony",
    "Disable an assigned extension",
    ref("extension", "extension"),
    text("reason"),
)
def disable_extension_guard(ctx: ActionContext) -> dict[str, Any]:
    extension = ctx.record("extension", ctx.param("extension"))
    reason = ctx.reason("disable_reason_short", "disable reason is too short")
    ctx.require_status(extension, ("assigned",), "extension_not_assigned", "only assigned disables")
    done = ctx.move("extension", extension["id"], "disabled", reason)
    return ctx.result_of(done, "extension", "number", "status")


@action(
    "retire_ivr_flow_guard",
    "telephony",
    "Retire a live IVR flow",
    ref("flow", "ivr_flow"),
    text("reason"),
)
def retire_ivr_flow_guard(ctx: ActionContext) -> dict[str, Any]:
    flow = ctx.record("ivr_flow", ctx.param("flow"))
    reason = ctx.reason("retire_reason_short", "retire reason is too short")
    ctx.require_status(flow, ("live",), "flow_not_live", "only live retires")
    done = ctx.move("ivr_flow", flow["id"], "retired", reason)
    return ctx.result_of(done, "flow", "name", "version", "status")


@action(
    "hold_recording_guard",
    "telephony",
    "Place a stored recording on legal hold",
    ref("recording", "recording"),
    text("reason"),
)
def hold_recording_guard(ctx: ActionContext) -> dict[str, Any]:
    recording = ctx.record("recording", ctx.param("recording"))
    reason = ctx.reason("hold_reason_short", "hold reason is too short")
    ctx.require_status(
        recording, ("stored", "reviewed"), "recording_deleted", "deleted recordings stay"
    )
    done = ctx.move("recording", recording["id"], "legal_hold", reason)
    return ctx.result_of(done, "recording", "status", duration_seconds=done["duration_seconds"])
