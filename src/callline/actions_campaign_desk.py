"""Campaign desk actions with cross-entity guards.

Each handler refuses with a stable code before mutating anything, so a
refused action leaves every record exactly as it was.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, money, ref, text

OPEN_LEAD = ("new", "queued", "contacted")
ATTEMPT_CAP = 6
# The lifecycle reaches converted and exhausted through queued/contacted.
LEAD_PATHS = {
    "new": ("queued", "contacted"),
    "queued": ("contacted",),
    "contacted": (),
}


def _walk_lead(
    ctx: ActionContext, lead: dict[str, Any], final: str, reason: str = ""
) -> dict[str, Any]:
    current = lead
    for step in (*LEAD_PATHS[str(lead["status"])], final):
        current = ctx.move("lead", current["id"], step, reason if step == final else "")
    return current


@action(
    ActionSpec(
        "exhaust_lead_attempts_guard",
        "campaigns",
        "Exhaust a lead that has used every attempt",
        "exhaust_lead_attempts_guard",
        (ref("lead", "lead"), text("reason")),
    )
)
def exhaust_lead_attempts_guard(ctx: ActionContext) -> dict[str, Any]:
    lead = ctx.record("lead", ctx.param("lead"))
    ctx.require(lead["status"] in OPEN_LEAD, "lead_not_open", "lead is not open")
    recorded = ctx.tally("SELECT COUNT(*) FROM lead_attempt WHERE lead = ?", (lead["id"],))
    ctx.require(
        recorded >= ATTEMPT_CAP and lead["attempts"] >= ATTEMPT_CAP,
        "lead_attempts_remaining",
        f"lead has {recorded} recorded attempts, cap is {ATTEMPT_CAP}",
    )
    converted = ctx.tally(
        "SELECT COUNT(*) FROM lead_attempt WHERE lead = ? AND outcome = 'converted'",
        (lead["id"],),
    )
    ctx.require(converted == 0, "lead_already_converted", "lead already converted")
    current = _walk_lead(ctx, lead, "converted")
    current = ctx.move("lead", current["id"], "exhausted", ctx.param("reason"))
    return {"lead": current["code"], "status": current["status"], "attempts": recorded}


@action(
    ActionSpec(
        "convert_lead_sale_disposition",
        "campaigns",
        "Convert a lead under an active sale disposition",
        "convert_lead_sale_disposition",
        (
            ref("lead", "lead"),
            ref("disposition", "disposition"),
            ref("agent", "agent"),
            text("attempted_at"),
        ),
    )
)
def convert_lead_sale_disposition(ctx: ActionContext) -> dict[str, Any]:
    lead = ctx.record("lead", ctx.param("lead"))
    disposition = ctx.record("disposition", ctx.param("disposition"))
    ctx.require(lead["status"] in OPEN_LEAD, "lead_not_open", "lead is not open")
    ctx.require(
        disposition["status"] == "active",
        "disposition_retired",
        "disposition is not active",
    )
    ctx.require(
        bool(disposition["counts_as_sale"]),
        "disposition_not_sale",
        "disposition does not count as a sale",
    )
    ctx.require(
        lead["attempts"] < ATTEMPT_CAP,
        "lead_attempts_exhausted",
        "lead has used every attempt",
    )
    consent = ctx.tally(
        "SELECT COUNT(*) FROM consent_record WHERE customer_ref = ? AND purpose = "
        "'campaign_calling' AND status = 'active' AND granted = 1",
        (lead["phone_number"],),
    )
    ctx.require(consent > 0, "lead_no_consent", "no active campaign-calling consent")
    attempt = ctx.create(
        "lead_attempt",
        {
            "lead": lead["id"],
            "agent": ctx.param("agent"),
            "attempted_at": ctx.param("attempted_at"),
            "outcome": "converted",
        },
    )
    attempts = lead["attempts"] + 1
    ctx.update(
        "lead",
        lead["id"],
        {"attempts": attempts, "last_attempt_at": ctx.param("attempted_at")},
    )
    current = _walk_lead(ctx, lead, "converted")
    return {
        "lead": current["code"],
        "status": current["status"],
        "attempt": attempt["code"],
        "attempts": attempts,
        "disposition": disposition["name"],
    }


@action(
    ActionSpec(
        "pause_campaign_budget_guard",
        "campaigns",
        "Pause an active campaign whose budget is spent",
        "pause_campaign_budget_guard",
        (ref("campaign", "campaign"), money("spent_cents"), text("reason")),
    )
)
def pause_campaign_budget_guard(ctx: ActionContext) -> dict[str, Any]:
    campaign = ctx.record("campaign", ctx.param("campaign"))
    ctx.require(campaign["status"] == "active", "campaign_not_active", "campaign is not active")
    spent = int(ctx.param("spent_cents"))
    ctx.require(
        spent >= campaign["budget"],
        "campaign_budget_remaining",
        f"spent {spent} of {campaign['budget']} budget cents",
    )
    converted = ctx.tally(
        "SELECT COUNT(*) FROM lead l JOIN campaign_list cl ON cl.id = l.list "
        "WHERE cl.campaign = ? AND l.status = 'converted'",
        (campaign["id"],),
    )
    paused = ctx.move("campaign", campaign["id"], "paused", ctx.param("reason"))
    return {
        "campaign": paused["code"],
        "status": paused["status"],
        "budget_cents": campaign["budget"],
        "spent_cents": spent,
        "converted": converted,
        "target_conversions": campaign["target_conversions"],
        "cost_per_conversion_cents": spent // converted if converted else spent,
    }


@action(
    ActionSpec(
        "retire_script_superseded",
        "campaigns",
        "Retire an active script superseded by a newer version",
        "retire_script_superseded",
        (ref("script", "script"), text("reason")),
    )
)
def retire_script_superseded(ctx: ActionContext) -> dict[str, Any]:
    script = ctx.record("script", ctx.param("script"))
    ctx.require(script["status"] == "active", "script_not_active", "script is not active")
    newer = ctx.tally(
        "SELECT COUNT(*) FROM script WHERE name = ? AND version > ? AND status = 'active'",
        (script["name"], script["version"]),
    )
    ctx.require(newer > 0, "script_not_superseded", "no newer active version of this script")
    retired = ctx.move("script", script["id"], "retired", ctx.param("reason"))
    return {
        "script": retired["code"],
        "status": retired["status"],
        "version": script["version"],
        "newer_active": newer,
    }


@action(
    ActionSpec(
        "archive_knowledge_reviewed",
        "campaigns",
        "Archive a reviewed article replaced in its category",
        "archive_knowledge_reviewed",
        (ref("article", "knowledge_article"), text("reviewed_on"), text("reason")),
    )
)
def archive_knowledge_reviewed(ctx: ActionContext) -> dict[str, Any]:
    article = ctx.record("knowledge_article", ctx.param("article"))
    ctx.require(
        article["status"] in ("published", "review_due"),
        "knowledge_not_live",
        "article is not published or due for review",
    )
    ctx.require(
        str(ctx.param("reviewed_on")) >= str(article["review_due_on"]),
        "knowledge_review_not_due",
        f"review is due {article['review_due_on']}",
    )
    replacements = ctx.tally(
        "SELECT COUNT(*) FROM knowledge_article WHERE category = ? AND id != ? "
        "AND status = 'published' AND review_due_on > ?",
        (article["category"], article["id"], article["review_due_on"]),
    )
    ctx.require(
        replacements > 0,
        "knowledge_no_replacement",
        "no newer published article in this category",
    )
    archived = ctx.move("knowledge_article", article["id"], "archived", ctx.param("reason"))
    return {
        "article": archived["code"],
        "status": archived["status"],
        "category": article["category"],
        "replacements": replacements,
    }
