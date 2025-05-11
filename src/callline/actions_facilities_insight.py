"""Facilities insight actions with cross-entity guards.

Vendor suspension waits for open orders to clear, order cancellation
stays inside the expected-delivery window, licence expiry follows the
contract date, and seat release clears the holder only from an
assigned workstation. Refusals carry stable codes and write nothing.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.specs import date_f, ref, text


@action(
    "suspend_vendor_guard",
    "facilities",
    "Suspend an active vendor with no open purchase orders",
    ref("vendor", "vendor"),
    text("reason"),
)
def suspend_vendor_guard(ctx: ActionContext) -> dict[str, Any]:
    vendor = ctx.record("vendor", ctx.param("vendor"))
    reason = ctx.reason("vendor_reason_short", "suspension reason is too short")
    ctx.require_status(
        vendor, ("active",), "vendor_not_active", "only an active vendor can be suspended"
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM purchase_order WHERE vendor = ? AND status IN ('draft','approved')",
        (vendor["id"],),
        "vendor_has_open_orders",
        "vendor still has open purchase orders",
    )
    live_licences = ctx.tally(
        "SELECT COUNT(*) FROM software_license WHERE vendor = ? "
        "AND status IN ('active','expiring')",
        (vendor["id"],),
    )
    done = ctx.move("vendor", vendor["id"], "suspended", reason)
    return ctx.result_of(done, "vendor", "name", "category", "status", live_licences=live_licences)


@action(
    "cancel_purchase_order_guard",
    "facilities",
    "Cancel an open purchase order before its expected date",
    ref("order", "purchase_order"),
    date_f("decided_on"),
    text("reason"),
)
def cancel_purchase_order_guard(ctx: ActionContext) -> dict[str, Any]:
    order = ctx.record("purchase_order", ctx.param("order"))
    reason = ctx.reason("order_reason_short", "cancellation reason is too short")
    ctx.require_status(
        order,
        ("draft", "approved"),
        "order_not_cancellable",
        "only a draft or approved order can be cancelled",
    )
    decided_after_order = ctx.age_days(ctx.param("decided_on"), order["ordered_on"])
    days_to_expected = ctx.age_days(order["expected_on"], ctx.param("decided_on"))
    ctx.guards(
        (
            decided_after_order >= 0,
            "order_cancelled_before_ordered",
            "cancellation predates the order date",
        ),
        (
            days_to_expected >= 0,
            "order_cancelled_after_expected",
            "cancellation is after the expected delivery date",
        ),
        (
            int(order["amount"]) > 0,
            "order_amount_not_positive",
            "order amount must be positive",
        ),
    )
    vendor = ctx.record("vendor", order["vendor"])
    done = ctx.move("purchase_order", order["id"], "cancelled", reason)
    return ctx.result_of(
        done,
        "order",
        "status",
        vendor=vendor["code"],
        amount_cents=done["amount"],
        days_to_expected=days_to_expected,
    )


@action(
    "expire_software_license_guard",
    "facilities",
    "Expire a licence on or after its expiry date",
    ref("license", "software_license"),
    date_f("as_of"),
    text("reason"),
)
def expire_software_license_guard(ctx: ActionContext) -> dict[str, Any]:
    licence = ctx.record("software_license", ctx.param("license"))
    reason = ctx.reason("licence_reason_short", "expiry reason is too short")
    ctx.require_status(
        licence,
        ("active", "expiring"),
        "licence_not_expirable",
        "only an active or expiring licence can expire",
    )
    days_past_expiry = ctx.age_days(ctx.param("as_of"), licence["expires_on"])
    ctx.require(
        days_past_expiry >= 0,
        "licence_not_yet_expired",
        "licence expiry date has not been reached",
    )
    successor = ctx.tally(
        "SELECT COUNT(*) FROM software_license WHERE product = ? AND id != ? "
        "AND status IN ('active','expiring') AND expires_on > ?",
        (licence["product"], licence["id"], licence["expires_on"]),
    )
    done = ctx.move_through("software_license", licence, "expiring", "expired", reason)
    return ctx.result_of(
        done,
        "license",
        "product",
        "seats",
        "status",
        days_past_expiry=days_past_expiry,
        successors=successor,
    )


@action(
    "release_workstation_guard",
    "facilities",
    "Release an assigned workstation and clear its holder",
    ref("workstation", "workstation"),
    text("reason"),
)
def release_workstation_guard(ctx: ActionContext) -> dict[str, Any]:
    seat = ctx.record("workstation", ctx.param("workstation"))
    reason = ctx.reason("workstation_reason_short", "release reason is too short")
    ctx.require_status(
        seat,
        ("assigned",),
        "workstation_not_assigned",
        "only an assigned workstation can be released",
    )
    ctx.require(
        seat["agent"] is not None,
        "workstation_without_agent",
        "assigned workstation has no recorded agent",
    )
    agent = ctx.record("agent", seat["agent"])
    site = ctx.record("site", seat["site"])
    ctx.update("workstation", seat["id"], {"agent": None})
    done = ctx.move("workstation", seat["id"], "available", reason)
    return ctx.result_of(
        done,
        "workstation",
        "label",
        "status",
        site=site["code"],
        released_agent=agent["code"],
    )
