"""Compliance-desk actions with cross-record guards.

Refusals carry a stable code and happen before any write, so a refused
call leaves every record untouched inside the action transaction.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ActionSpec, ref, text

_NEXT_SEVERITY = {"low": "medium", "medium": "high", "high": "critical", "critical": "critical"}


@action(
    ActionSpec(
        "escalate_overdue_finding",
        "compliance",
        "Escalate an overdue audit finding one severity step",
        "escalate_overdue_finding",
        (ref("finding", "audit_finding"), text("as_of"), text("reason")),
    )
)
def escalate_overdue_finding(ctx: ActionContext) -> dict[str, Any]:
    finding = ctx.record("audit_finding", ctx.param("finding"))
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, "escalation_reason_short", "escalation reason is too short")
    ctx.require_status(
        finding, ("open", "in_progress"), "finding_not_open", "only an open finding escalates"
    )
    days_overdue = (
        date.fromisoformat(str(ctx.param("as_of"))) - date.fromisoformat(str(finding["due_on"]))
    ).days
    ctx.require(days_overdue > 0, "finding_not_overdue", "finding is not past its due date")
    ctx.require(
        not (finding["severity"] == "critical" and finding["status"] == "in_progress"),
        "finding_already_escalated",
        "critical finding is already being worked",
    )
    raised = _NEXT_SEVERITY[str(finding["severity"])]
    if raised != finding["severity"]:
        ctx.update("audit_finding", finding["id"], {"severity": raised})
    done = finding
    if finding["status"] == "open":
        done = ctx.move("audit_finding", finding["id"], "in_progress", reason)
    return {
        "finding": done["code"],
        "severity_from": finding["severity"],
        "severity_to": raised,
        "status": done["status"],
        "days_overdue": days_overdue,
    }


@action(
    ActionSpec(
        "close_data_request_guard",
        "compliance",
        "Fulfil a data request once its guards clear",
        "close_data_request_guard",
        (ref("request", "data_request"), text("completed_on"), text("reason")),
    )
)
def close_data_request_guard(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("data_request", ctx.param("request"))
    completed_on = str(ctx.param("completed_on"))
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, "closure_reason_short", "closure reason is too short")
    ctx.require_status(
        request,
        ("in_progress",),
        "request_not_in_progress",
        "only an in-progress data request can be fulfilled",
    )
    ctx.require(
        completed_on >= str(request["received_on"]),
        "request_completed_before_received",
        "completion predates receipt of the request",
    )
    if request["kind"] == "erasure":
        ctx.require_zero(
            "SELECT COUNT(*) FROM consent_record WHERE customer_ref = ? "
            "AND status = 'active' AND granted = 1",
            (request["requester_ref"],),
            "erasure_blocked_by_active_consent",
            "requester still holds active granted consent",
        )
    done = ctx.move("data_request", request["id"], "fulfilled", reason)
    late_days = max(
        0, (date.fromisoformat(completed_on) - date.fromisoformat(str(request["due_on"]))).days
    )
    return {
        "request": done["code"],
        "kind": done["kind"],
        "status": done["status"],
        "late_days": late_days,
    }


@action(
    ActionSpec(
        "withdraw_consent_cascade_guard",
        "compliance",
        "Withdraw every active granted consent for one customer",
        "withdraw_consent_cascade_guard",
        (ref("consent", "consent_record"), text("reason")),
    )
)
def withdraw_consent_cascade_guard(ctx: ActionContext) -> dict[str, Any]:
    consent = ctx.record("consent_record", ctx.param("consent"))
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, "withdrawal_reason_short", "withdrawal reason is too short")
    ctx.require_status(
        consent, ("active",), "consent_not_active", "only active consent can be withdrawn"
    )
    ctx.require(int(consent["granted"]) == 1, "consent_not_granted", "consent was never granted")
    rows = ctx.store.conn.execute(
        "SELECT id, code FROM consent_record WHERE customer_ref = ? "
        "AND status = 'active' AND granted = 1 ORDER BY code",
        (consent["customer_ref"],),
    ).fetchall()
    codes = [str(row[1]) for row in rows]
    for row in rows:
        ctx.move("consent_record", int(row[0]), "withdrawn", reason)
    return {
        "consent": consent["code"],
        "customer_ref": consent["customer_ref"],
        "withdrawn": len(codes),
        "codes": codes,
    }
