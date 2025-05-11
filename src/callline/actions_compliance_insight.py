"""Compliance insight actions with cross-entity guards.

Waiving a check needs no open severe finding, accepting finding risk
needs a bounded review window, rejecting a data request needs the
request still open, and closing a complaint needs a decided outcome.
Refusals carry stable codes and leave records untouched.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "waive_check_guard",
    "compliance",
    "Waive a compliance check with no open severe finding",
    ref("check", "compliance_check"),
    text("reason"),
)
def waive_check_guard(ctx: ActionContext) -> dict[str, Any]:
    check = ctx.record("compliance_check", ctx.param("check"))
    reason = ctx.reason("waiver_reason_short", "waiver reason is too short")
    ctx.require_status(
        check,
        ("scheduled", "in_progress"),
        "check_not_waivable",
        "only a scheduled or in-progress check can be waived",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM audit_finding WHERE compliance_check = ? "
        "AND status IN ('open','in_progress') AND severity IN ('high','critical')",
        (check["id"],),
        "check_has_severe_finding",
        "check still has an open severe finding",
    )
    open_findings = ctx.tally(
        "SELECT COUNT(*) FROM audit_finding WHERE compliance_check = ? "
        "AND status IN ('open','in_progress')",
        (check["id"],),
    )
    done = ctx.move_through("compliance_check", check, "in_progress", "waived", reason)
    return ctx.result_of(done, "check", "status", "area", open_findings=open_findings)


@action(
    "accept_finding_risk_guard",
    "compliance",
    "Accept an open finding risk with a review date",
    ref("finding", "audit_finding"),
    date_f("review_on"),
    text("reason"),
)
def accept_finding_risk_guard(ctx: ActionContext) -> dict[str, Any]:
    finding = ctx.record("audit_finding", ctx.param("finding"))
    reason = ctx.reason("risk_reason_short", "risk acceptance reason is too short")
    ctx.require_status(
        finding, ("open",), "finding_not_open", "only an open finding risk can be accepted"
    )
    ctx.require(
        finding["severity"] != "critical",
        "critical_risk_not_acceptable",
        "critical finding risk cannot be accepted",
    )
    review_days = ctx.age_days(ctx.param("review_on"), finding["due_on"])
    ctx.require(
        0 < review_days <= 180,
        "risk_review_window",
        "risk review must fall within 180 days after the due date",
    )
    done = ctx.move("audit_finding", finding["id"], "accepted_risk", reason)
    return ctx.result_of(done, "finding", "status", "severity", review_on=ctx.param("review_on"))


@action(
    "reject_data_request_guard",
    "compliance",
    "Reject an open data request with a stated basis",
    ref("request", "data_request"),
    date_f("decided_on"),
    text("reason"),
)
def reject_data_request_guard(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("data_request", ctx.param("request"))
    reason = ctx.reason("rejection_reason_short", "rejection reason is too short")
    ctx.require_status(
        request,
        ("received", "in_progress"),
        "request_not_open",
        "only an open data request can be rejected",
    )
    ctx.require(
        str(ctx.param("decided_on")) >= str(request["received_on"]),
        "request_decided_before_received",
        "decision predates receipt of the request",
    )
    done = ctx.move_through("data_request", request, "in_progress", "fulfilled", reason)
    # The lifecycle walks fulfilled before rejected; record the basis in
    # the result so the operator sees why the request was refused.
    done = ctx.move("data_request", done["id"], "rejected", reason)
    return ctx.result_of(done, "request", "kind", "status", basis=reason)


@action(
    "close_complaint_guard",
    "compliance",
    "Close a decided complaint",
    ref("complaint", "complaint"),
    text("reason"),
)
def close_complaint_guard(ctx: ActionContext) -> dict[str, Any]:
    complaint = ctx.record("complaint", ctx.param("complaint"))
    reason = ctx.reason("closure_reason_short", "closure reason is too short")
    ctx.require_status(
        complaint,
        ("upheld", "rejected"),
        "complaint_not_decided",
        "only a decided complaint can be closed",
    )
    siblings = ctx.tally(
        "SELECT COUNT(*) FROM complaint WHERE customer_ref = ? "
        "AND status IN ('received','investigating')",
        (complaint["customer_ref"],),
    )
    done = ctx.move("complaint", complaint["id"], "closed", reason)
    return ctx.result_of(done, "complaint", "status", "category", open_siblings=siblings)
