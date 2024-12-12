"""Finance depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "approve_budget_guard",
    "finance",
    "Approve a draft budget",
    ref("budget", "budget"),
    text("reason"),
)
def approve_budget_guard(ctx: ActionContext) -> dict[str, Any]:
    budget = ctx.record("budget", ctx.param("budget"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(budget, ("draft",), "budget_not_draft", "only draft approves")
    ctx.require(int(budget["amount"]) > 0, "budget_empty", "budget has no amount")
    done = ctx.move("budget", budget["id"], "approved", reason)
    return ctx.result_of(done, "budget", "name", "status", amount=done["amount"])


@action(
    "calculate_payroll_guard",
    "finance",
    "Calculate a draft payroll run",
    ref("run", "payroll_run"),
    text("reason"),
)
def calculate_payroll_guard(ctx: ActionContext) -> dict[str, Any]:
    run = ctx.record("payroll_run", ctx.param("run"))
    reason = ctx.reason("calculate_reason_short", "calculate reason is too short")
    ctx.require_status(run, ("draft",), "payroll_not_draft", "only draft calculates")
    ctx.require(int(run["headcount"]) > 0, "payroll_no_headcount", "payroll has no headcount")
    done = ctx.move("payroll_run", run["id"], "calculated", reason)
    return ctx.result_of(
        done, "run", "status", gross_total=done["gross_total"], headcount=done["headcount"]
    )


@action(
    "submit_timesheet_guard",
    "finance",
    "Submit an open timesheet",
    ref("timesheet", "timesheet"),
    text("reason"),
)
def submit_timesheet_guard(ctx: ActionContext) -> dict[str, Any]:
    sheet = ctx.record("timesheet", ctx.param("timesheet"))
    reason = ctx.reason("submit_reason_short", "submit reason is too short")
    ctx.require_status(sheet, ("open",), "timesheet_not_open", "only open submits")
    done = ctx.move("timesheet", sheet["id"], "submitted", reason)
    return ctx.result_of(
        done,
        "timesheet",
        "status",
        regular_hours=done["regular_hours"],
        overtime_hours=done["overtime_hours"],
    )


@action(
    "approve_bonus_guard",
    "finance",
    "Approve a nominated bonus award",
    ref("award", "bonus_award"),
    text("reason"),
)
def approve_bonus_guard(ctx: ActionContext) -> dict[str, Any]:
    award = ctx.record("bonus_award", ctx.param("award"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(award, ("nominated",), "bonus_not_nominated", "only nominated approves")
    ctx.require(int(award["amount"]) > 0, "bonus_empty", "bonus has no amount")
    done = ctx.move("bonus_award", award["id"], "approved", reason)
    return ctx.result_of(done, "award", "reason", "status", amount=done["amount"])
