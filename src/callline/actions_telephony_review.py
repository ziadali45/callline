"""Telephony review actions: trunk decommission and recording deletion.

Decommission refuses while extensions at the site are assigned;
deletion requires reviewed status and retention already elapsed.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "decommission_trunk_review_guard",
    "telephony",
    "Decommission a suspended trunk with no assigned site extensions",
    ref("trunk", "trunk"),
    text("reason"),
)
def decommission_trunk_review_guard(ctx: ActionContext) -> dict[str, Any]:
    trunk = ctx.record("trunk", ctx.param("trunk"))
    reason = ctx.reason("trunk_decommission_reason_short")
    ctx.require_status(
        trunk, ("suspended",), "trunk_not_suspended", "only a suspended trunk can decommission"
    )
    assigned = ctx.tally(
        "SELECT COUNT(*) FROM extension WHERE site = ? AND status = 'assigned'",
        (trunk["site"],),
    )
    ctx.require(assigned == 0, "trunk_extensions_assigned", "site still has assigned extensions")
    done = ctx.move("trunk", trunk["id"], "decommissioned", reason)
    return ctx.result_of(done, "trunk", "status", assigned_extensions=assigned)


@action(
    "delete_recording_review_guard",
    "telephony",
    "Delete a reviewed recording past its retention date",
    ref("recording", "recording"),
    date_f("as_of"),
    text("reason"),
)
def delete_recording_review_guard(ctx: ActionContext) -> dict[str, Any]:
    recording = ctx.record("recording", ctx.param("recording"))
    reason = ctx.reason("recording_delete_reason_short")
    ctx.require_status(
        recording,
        ("reviewed",),
        "recording_not_reviewed",
        "only a reviewed recording can be deleted",
    )
    ctx.require(
        str(recording["retention_until"]) < str(ctx.param("as_of")),
        "recording_retention_live",
        "recording retention has not elapsed",
    )
    done = ctx.move("recording", recording["id"], "deleted", reason)
    return ctx.result_of(done, "recording", "status", "retention_until")
