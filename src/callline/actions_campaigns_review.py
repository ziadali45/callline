"""Campaigns review actions: target completion and list exhaustion.

Completion requires converted leads to reach the campaign target;
exhaustion requires every lead on the list to be terminal.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "complete_campaign_review_guard",
    "campaigns",
    "Complete an active campaign that reached its conversion target",
    ref("campaign", "campaign"),
    text("reason"),
)
def complete_campaign_review_guard(ctx: ActionContext) -> dict[str, Any]:
    campaign = ctx.record("campaign", ctx.param("campaign"))
    reason = ctx.reason("campaign_complete_reason_short")
    ctx.require_status(
        campaign, ("active",), "campaign_not_active", "only an active campaign can complete"
    )
    converted = ctx.tally(
        "SELECT COUNT(*) FROM lead l JOIN campaign_list cl ON cl.id = l.list "
        "WHERE cl.campaign = ? AND l.status = 'converted'",
        (campaign["id"],),
    )
    ctx.require(
        converted >= int(campaign["target_conversions"]),
        "campaign_target_unmet",
        "converted leads have not reached the target",
    )
    done = ctx.move_through("campaign", campaign, "paused", "completed", reason)
    return ctx.result_of(
        done,
        "campaign",
        "status",
        converted=converted,
        target_conversions=campaign["target_conversions"],
    )


@action(
    "exhaust_list_review_guard",
    "campaigns",
    "Exhaust an in-use lead list whose leads are all terminal",
    ref("campaign_list", "campaign_list"),
    text("reason"),
)
def exhaust_list_review_guard(ctx: ActionContext) -> dict[str, Any]:
    lead_list = ctx.record("campaign_list", ctx.param("campaign_list"))
    reason = ctx.reason("list_exhaust_reason_short")
    ctx.require_status(
        lead_list, ("in_use",), "list_not_in_use", "only an in-use list can be exhausted"
    )
    open_leads = ctx.tally(
        "SELECT COUNT(*) FROM lead WHERE list = ? AND status IN ('new','queued','contacted')",
        (lead_list["id"],),
    )
    ctx.require(open_leads == 0, "list_leads_open", "list still has open leads")
    done = ctx.move("campaign_list", lead_list["id"], "exhausted", reason)
    return ctx.result_of(done, "campaign_list", "status", open_leads=open_leads)
