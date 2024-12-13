"""Campaigns depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "pause_campaign_guard",
    "campaigns",
    "Pause an active campaign",
    ref("campaign", "campaign"),
    text("reason"),
)
def pause_campaign_guard(ctx: ActionContext) -> dict[str, Any]:
    campaign = ctx.record("campaign", ctx.param("campaign"))
    reason = ctx.reason("pause_reason_short", "pause reason is too short")
    ctx.require_status(campaign, ("active",), "campaign_not_active", "only active pauses")
    done = ctx.move("campaign", campaign["id"], "paused", reason)
    return ctx.result_of(done, "campaign", "name", "status", budget=done["budget"])


@action(
    "ready_campaign_list_guard",
    "campaigns",
    "Mark a loading campaign list ready",
    ref("list", "campaign_list"),
    text("reason"),
)
def ready_campaign_list_guard(ctx: ActionContext) -> dict[str, Any]:
    lst = ctx.record("campaign_list", ctx.param("list"))
    reason = ctx.reason("ready_reason_short", "ready reason is too short")
    ctx.require_status(lst, ("loading",), "list_not_loading", "only loading readies")
    ctx.require(int(lst["record_count"]) > 0, "list_empty", "list has no records")
    done = ctx.move("campaign_list", lst["id"], "ready", reason)
    return ctx.result_of(
        done, "list", "name", "source", "status", record_count=done["record_count"]
    )


@action("queue_lead_guard", "campaigns", "Queue a new lead", ref("lead", "lead"), text("reason"))
def queue_lead_guard(ctx: ActionContext) -> dict[str, Any]:
    lead = ctx.record("lead", ctx.param("lead"))
    reason = ctx.reason("queue_reason_short", "queue reason is too short")
    ctx.require_status(lead, ("new",), "lead_not_new", "only new queues")
    done = ctx.move("lead", lead["id"], "queued", reason)
    return ctx.result_of(done, "lead", "name", "priority", "status")


@action(
    "approve_script_guard",
    "campaigns",
    "Approve a draft script",
    ref("script", "script"),
    text("reason"),
)
def approve_script_guard(ctx: ActionContext) -> dict[str, Any]:
    script = ctx.record("script", ctx.param("script"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(script, ("draft",), "script_not_draft", "only draft approves")
    done = ctx.move("script", script["id"], "approved", reason)
    return ctx.result_of(done, "script", "name", "version", "status")
