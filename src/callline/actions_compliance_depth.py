"""Compliance depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "start_check_guard",
    "compliance",
    "Start a scheduled compliance check",
    ref("check", "compliance_check"),
    text("reason"),
)
def start_check_guard(ctx: ActionContext) -> dict[str, Any]:
    check = ctx.record("compliance_check", ctx.param("check"))
    reason = ctx.reason("start_reason_short", "start reason is too short")
    ctx.require_status(check, ("scheduled",), "check_not_scheduled", "only scheduled starts")
    done = ctx.move("compliance_check", check["id"], "in_progress", reason)
    return ctx.result_of(done, "check", "name", "area", "status")


@action(
    "progress_finding_guard",
    "compliance",
    "Progress an open audit finding",
    ref("finding", "audit_finding"),
    text("reason"),
)
def progress_finding_guard(ctx: ActionContext) -> dict[str, Any]:
    finding = ctx.record("audit_finding", ctx.param("finding"))
    reason = ctx.reason("progress_reason_short", "progress reason is too short")
    ctx.require_status(finding, ("open",), "finding_not_open", "only open progresses")
    done = ctx.move("audit_finding", finding["id"], "in_progress", reason)
    return ctx.result_of(done, "finding", "title", "severity", "status")


@action(
    "progress_data_request_guard",
    "compliance",
    "Progress a received data request",
    ref("request", "data_request"),
    text("reason"),
)
def progress_data_request_guard(ctx: ActionContext) -> dict[str, Any]:
    request = ctx.record("data_request", ctx.param("request"))
    reason = ctx.reason("progress_reason_short", "progress reason is too short")
    ctx.require_status(request, ("received",), "request_not_received", "only received progresses")
    done = ctx.move("data_request", request["id"], "in_progress", reason)
    return ctx.result_of(done, "request", "kind", "status")


@action(
    "contain_breach_guard",
    "compliance",
    "Contain a reported breach incident",
    ref("incident", "breach_incident"),
    text("reason"),
)
def contain_breach_guard(ctx: ActionContext) -> dict[str, Any]:
    incident = ctx.record("breach_incident", ctx.param("incident"))
    reason = ctx.reason("contain_reason_short", "contain reason is too short")
    ctx.require_status(incident, ("reported",), "breach_not_reported", "only reported contains")
    done = ctx.move("breach_incident", incident["id"], "contained", reason)
    return ctx.result_of(
        done, "incident", "title", "severity", "status", records_affected=done["records_affected"]
    )
