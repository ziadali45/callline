"""Facilities depth actions with cross-entity guards."""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import ref, text


@action(
    "activate_site_guard",
    "facilities",
    "Activate a planned site",
    ref("site", "site"),
    text("reason"),
)
def activate_site_guard(ctx: ActionContext) -> dict[str, Any]:
    site = ctx.record("site", ctx.param("site"))
    reason = ctx.reason("activate_reason_short", "activate reason is too short")
    ctx.require_status(site, ("planned",), "site_not_planned", "only planned activates")
    ctx.require(int(site["capacity_seats"]) > 0, "site_no_capacity", "site has no seats")
    done = ctx.move("site", site["id"], "active", reason)
    return ctx.result_of(done, "site", "name", "city", "status")


@action(
    "maintain_workstation_guard",
    "facilities",
    "Send a workstation to maintenance",
    ref("workstation", "workstation"),
    text("reason"),
)
def maintain_workstation_guard(ctx: ActionContext) -> dict[str, Any]:
    desk = ctx.record("workstation", ctx.param("workstation"))
    reason = ctx.reason("maintain_reason_short", "maintain reason is too short")
    ctx.require_status(
        desk, ("available", "assigned"), "workstation_retired", "retired workstations stay"
    )
    done = ctx.move("workstation", desk["id"], "maintenance", reason)
    return ctx.result_of(done, "workstation", "label", "status")


@action(
    "issue_headset_guard",
    "facilities",
    "Issue an in-stock headset",
    ref("headset", "headset_asset"),
    text("reason"),
)
def issue_headset_guard(ctx: ActionContext) -> dict[str, Any]:
    headset = ctx.record("headset_asset", ctx.param("headset"))
    reason = ctx.reason("issue_reason_short", "issue reason is too short")
    ctx.require_status(headset, ("in_stock",), "headset_not_in_stock", "only in-stock issues")
    ctx.require(headset["agent"] is not None, "headset_no_agent", "headset has no agent")
    done = ctx.move("headset_asset", headset["id"], "issued", reason)
    return ctx.result_of(done, "headset", "serial", "model", "status")


@action(
    "approve_purchase_order_guard",
    "facilities",
    "Approve a draft purchase order",
    ref("order", "purchase_order"),
    text("reason"),
)
def approve_purchase_order_guard(ctx: ActionContext) -> dict[str, Any]:
    order = ctx.record("purchase_order", ctx.param("order"))
    reason = ctx.reason("approve_reason_short", "approve reason is too short")
    ctx.require_status(order, ("draft",), "order_not_draft", "only draft approves")
    vendor = ctx.record("vendor", order["vendor"])
    ctx.require(vendor["status"] == "active", "vendor_not_active", "vendor is not active")
    done = ctx.move("purchase_order", order["id"], "approved", reason)
    return ctx.result_of(done, "order", "description", "status", amount=done["amount"])
