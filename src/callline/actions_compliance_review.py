"""Compliance review actions: breach closure and request fulfilment.

Closure requires the regulator notification flag; fulfilment refuses
once the due date has passed so late work stays visible.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "close_breach_review_guard",
    "compliance",
    "Close a notified breach incident",
    ref("breach_incident", "breach_incident"),
    text("reason"),
)
def close_breach_review_guard(ctx: ActionContext) -> dict[str, Any]:
    breach = ctx.record("breach_incident", ctx.param("breach_incident"))
    reason = ctx.reason("breach_close_reason_short")
    ctx.require_status(
        breach, ("notified",), "breach_not_notified", "only a notified breach can close"
    )
    ctx.require(
        bool(breach["notified"]),
        "breach_notification_missing",
        "breach notification flag is not set",
    )
    done = ctx.move("breach_incident", breach["id"], "closed", reason)
    return ctx.result_of(done, "breach_incident", "status", "records_affected")


@action(
    "fulfil_data_request_review_guard",
    "compliance",
    "Fulfil an in-progress data request by its due date",
    ref("data_request", "data_request"),
    date_f("as_of"),
    text("reason"),
)
def fulfil_data_request_review_guard(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("data_request", ctx.param("data_request"))
    reason = ctx.reason("data_request_reason_short")
    ctx.require_status(
        request,
        ("in_progress",),
        "data_request_not_in_progress",
        "only an in-progress data request can be fulfilled",
    )
    ctx.require(
        str(ctx.param("as_of")) <= str(request["due_on"]),
        "data_request_overdue",
        "data request due date has passed",
    )
    done = ctx.move("data_request", request["id"], "fulfilled", reason)
    return ctx.result_of(done, "data_request", "status", "due_on")
