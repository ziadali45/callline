"""Campaigns insight actions with cross-entity guards.

Campaign completion checks its window and target, list exhaustion
checks lead states, script activation keeps one active version per
queue, and knowledge publication checks the review date. Refusals
carry stable codes and leave records untouched.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "complete_campaign_guard",
    "campaigns",
    "Complete an active or paused campaign after its window",
    ref("campaign", "campaign"),
    date_f("as_of"),
    text("reason"),
)
def complete_campaign_guard(ctx: ActionContext) -> dict[str, Any]:
    campaign = ctx.record("campaign", ctx.param("campaign"))
    reason = ctx.reason("campaign_reason_short", "completion reason is too short")
    ctx.require_status(
        campaign,
        ("active", "paused"),
        "campaign_not_live",
        "only a live campaign can complete",
    )
    ctx.require(
        str(ctx.param("as_of")) >= str(campaign["ends_on"]),
        "campaign_window_open",
        "campaign window has not ended",
    )
    converted = ctx.tally(
        "SELECT COUNT(*) FROM lead d JOIN campaign_list l ON l.id = d.list "
        "WHERE l.campaign = ? AND d.status = 'converted'",
        (campaign["id"],),
    )
    done = ctx.move_through("campaign", campaign, "paused", "completed", reason)
    return ctx.result_of(
        done,
        "campaign",
        "name",
        "status",
        converted=converted,
        target_conversions=done["target_conversions"],
        target_bp=converted * 10000 // max(int(done["target_conversions"]), 1),
    )


@action(
    "exhaust_campaign_list_guard",
    "campaigns",
    "Exhaust an in-use campaign list with no open leads",
    ref("list", "campaign_list"),
    text("reason"),
)
def exhaust_campaign_list_guard(ctx: ActionContext) -> dict[str, Any]:
    campaign_list = ctx.record("campaign_list", ctx.param("list"))
    reason = ctx.reason("list_reason_short", "exhaustion reason is too short")
    ctx.require_status(
        campaign_list, ("in_use",), "list_not_in_use", "only an in-use list exhausts"
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM lead WHERE list = ? AND status IN ('new','queued','contacted')",
        (campaign_list["id"],),
        "list_has_open_leads",
        "list still has open leads",
    )
    leads = ctx.tally("SELECT COUNT(*) FROM lead WHERE list = ?", (campaign_list["id"],))
    done = ctx.move("campaign_list", campaign_list["id"], "exhausted", reason)
    return ctx.result_of(done, "list", "name", "source", "status", leads=leads)


@action(
    "activate_script_guard",
    "campaigns",
    "Activate an approved script version",
    ref("script", "script"),
    text("reason"),
)
def activate_script_guard(ctx: ActionContext) -> dict[str, Any]:
    script = ctx.record("script", ctx.param("script"))
    reason = ctx.reason("script_reason_short", "activation reason is too short")
    ctx.require_status(
        script, ("approved",), "script_not_approved", "only an approved script activates"
    )
    ctx.require(
        bool(str(script["approved_by"] or "").strip()),
        "script_without_approver",
        "script has no recorded approver",
    )
    newer = ctx.tally(
        "SELECT COUNT(*) FROM script WHERE name = ? AND version > ? AND status = 'active'",
        (script["name"], script["version"]),
    )
    ctx.require(newer == 0, "script_newer_active", "a newer script version is active")
    done = ctx.move("script", script["id"], "active", reason)
    return ctx.result_of(done, "script", "name", "version", "status")


@action(
    "publish_knowledge_guard",
    "campaigns",
    "Publish a draft knowledge article with a future review date",
    ref("article", "knowledge_article"),
    date_f("as_of"),
    text("reason"),
)
def publish_knowledge_guard(ctx: ActionContext) -> dict[str, Any]:
    article = ctx.record("knowledge_article", ctx.param("article"))
    reason = ctx.reason("article_reason_short", "publication reason is too short")
    ctx.require_status(article, ("draft",), "article_not_draft", "only a draft article publishes")
    days_to_review = ctx.age_days(article["review_due_on"], ctx.param("as_of"))
    ctx.require(
        days_to_review > 0, "article_review_due", "article review date is not in the future"
    )
    done = ctx.move("knowledge_article", article["id"], "published", reason)
    return ctx.result_of(
        done,
        "article",
        "title",
        "category",
        "status",
        days_to_review=days_to_review,
    )
