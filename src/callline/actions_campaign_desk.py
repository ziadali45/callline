"""Campaign desk actions with cross-entity guards.

Each handler refuses with a stable code before mutating anything, so a
refused action leaves every record exactly as it was.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, ref, text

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
