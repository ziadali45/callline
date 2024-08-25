"""Estate-desk actions: stable-code refusals before any write.

Each handler checks the records around its target first: a seat only
takes an active agent from its own site who holds no other seat, a
headset only retires unheld after two years, a licence renews as a
successor inside its expiry window, an order only receives against an
active vendor, and a site only closes once its seats are retired and
its people have left. Refusals leave every record untouched inside
the action transaction.
"""

from __future__ import annotations

from typing import Any

from callline.actions_engine import ActionContext, action
from callline.clock import parse_date
from callline.specs import money, ref, text


def _reason(ctx: ActionContext, code: str, message: str) -> str:
    reason = str(ctx.param("reason")).strip()
    ctx.require(len(reason) >= 8, code, message)
    return reason


@action(
    "assign_workstation_guard",
    "facilities",
    "Assign an available workstation to an unseated active agent",
    ref("workstation", "workstation"),
    ref("agent", "agent"),
    text("reason"),
)
def assign_workstation_guard(ctx: ActionContext) -> dict[str, Any]:
    seat = ctx.record("workstation", ctx.param("workstation"))
    agent = ctx.record("agent", ctx.param("agent"))
    reason = _reason(ctx, "workstation_reason_short", "assignment reason is too short")
    ctx.require_status(
        seat, ("available",), "workstation_not_available", "only an available seat assigns"
    )
    ctx.require_status(agent, ("active",), "agent_not_active", "only an active agent takes a seat")
    ctx.require(
        agent["site"] is None or agent["site"] == seat["site"],
        "agent_site_mismatch",
        "agent belongs to a different site than the workstation",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM workstation WHERE agent = ? AND status = 'assigned'",
        (agent["id"],),
        "agent_already_seated",
        "agent already holds an assigned workstation",
    )
    ctx.update("workstation", seat["id"], {"agent": agent["id"]})
    done = ctx.move("workstation", seat["id"], "assigned", reason)
    site = ctx.record("site", seat["site"])
    return {
        "workstation": done["code"],
        "label": done["label"],
        "site": site["code"],
        "agent": agent["code"],
        "status": done["status"],
    }


@action(
    "retire_headset_guard",
    "facilities",
    "Retire an unheld headset aged at least two years",
    ref("headset", "headset_asset"),
    text("as_of"),
    text("reason"),
)
def retire_headset_guard(ctx: ActionContext) -> dict[str, Any]:
    headset = ctx.record("headset_asset", ctx.param("headset"))
    reason = _reason(ctx, "headset_reason_short", "retirement reason is too short")
    ctx.require_status(
        headset,
        ("in_stock", "repair"),
        "headset_not_retireable",
        "only an in-stock or repair headset retires",
    )
    ctx.require(
        headset["agent"] is None,
        "headset_still_assigned",
        "headset is still assigned to an agent",
    )
    as_of = parse_date(str(ctx.param("as_of")))
    purchased = parse_date(str(headset["purchased_on"]))
    if as_of is None or purchased is None:
        ctx.refuse("headset_bad_date", "retirement dates must be ISO calendar dates")
        raise AssertionError("unreachable")  # ctx.refuse always raises
    age_days = (as_of - purchased).days
    ctx.require(age_days >= 730, "headset_too_new_to_retire", "headset is under two years old")
    done = ctx.move_through("headset_asset", headset, "repair", "retired", reason)
    return {
        "headset": done["code"],
        "serial": done["serial"],
        "model": done["model"],
        "status": done["status"],
        "age_days": age_days,
        "cost_cents": done["cost"],
    }


@action(
    "renew_software_license",
    "facilities",
    "Renew a licence inside its expiry window as a successor",
    ref("license", "software_license"),
    text("as_of"),
    text("new_expires_on"),
    money("annual_cost"),
)
def renew_software_license(ctx: ActionContext) -> dict[str, Any]:
    licence = ctx.record("software_license", ctx.param("license"))
    ctx.require_status(
        licence,
        ("active", "expiring"),
        "licence_not_renewable",
        "only an active or expiring licence renews",
    )
    as_of = parse_date(str(ctx.param("as_of")))
    new_expires = parse_date(str(ctx.param("new_expires_on")))
    expires = parse_date(str(licence["expires_on"]))
    if as_of is None or new_expires is None or expires is None:
        ctx.refuse("licence_bad_date", "renewal dates must be ISO calendar dates")
        raise AssertionError("unreachable")  # ctx.refuse always raises
    days_left = (expires - as_of).days
    ctx.require(
        0 <= days_left <= 90,
        "licence_outside_renewal_window",
        f"licence expires in {days_left} days, outside the 90 day window",
    )
    ctx.require(
        new_expires > expires,
        "licence_expiry_not_extended",
        "the successor must expire after the current licence",
    )
    ctx.require(
        int(ctx.param("annual_cost")) > 0,
        "licence_cost_not_positive",
        "the successor annual cost must be positive",
    )
    if licence["vendor"] is not None:
        vendor = ctx.record("vendor", licence["vendor"])
        ctx.require_status(
            vendor, ("active",), "licence_vendor_not_active", "licence vendor is not active"
        )
    successor = ctx.create(
        "software_license",
        {
            "product": licence["product"],
            "vendor": licence["vendor"],
            "seats": licence["seats"],
            "annual_cost": int(ctx.param("annual_cost")),
            "expires_on": new_expires.isoformat(),
        },
    )
    done = licence
    if licence["status"] == "active":
        done = ctx.move("software_license", licence["id"], "expiring")
    return {
        "license": licence["code"],
        "successor": successor["code"],
        "product": licence["product"],
        "seats": licence["seats"],
        "status": done["status"],
        "successor_status": successor["status"],
        "expires_on": successor["expires_on"],
        "days_left": days_left,
    }


@action(
    "receive_purchase_order_guard",
    "facilities",
    "Receive an approved purchase order from an active vendor",
    ref("order", "purchase_order"),
    text("received_on"),
    text("reason"),
)
def receive_purchase_order_guard(ctx: ActionContext) -> dict[str, Any]:
    order = ctx.record("purchase_order", ctx.param("order"))
    reason = _reason(ctx, "order_reason_short", "receipt reason is too short")
    ctx.require_status(
        order, ("approved",), "order_not_approved", "only an approved order can be received"
    )
    vendor = ctx.record("vendor", order["vendor"])
    ctx.require_status(vendor, ("active",), "order_vendor_not_active", "order vendor is not active")
    received = parse_date(str(ctx.param("received_on")))
    ordered = parse_date(str(order["ordered_on"]))
    expected = parse_date(str(order["expected_on"]))
    if received is None or ordered is None or expected is None:
        ctx.refuse("order_bad_date", "receipt dates must be ISO calendar dates")
        raise AssertionError("unreachable")  # ctx.refuse always raises
    ctx.require(
        received >= ordered,
        "order_received_before_ordered",
        "receipt predates the order date",
    )
    ctx.require(
        int(order["amount"]) > 0, "order_amount_not_positive", "order amount must be positive"
    )
    done = ctx.move("purchase_order", order["id"], "received", reason)
    return {
        "order": done["code"],
        "vendor": vendor["code"],
        "status": done["status"],
        "amount_cents": done["amount"],
        "lead_days": (received - ordered).days,
        "late_days": max(0, (received - expected).days),
    }


@action(
    "close_site_guard",
    "facilities",
    "Close an active site with no live seats or people",
    ref("site", "site"),
    text("reason"),
)
def close_site_guard(ctx: ActionContext) -> dict[str, Any]:
    site = ctx.record("site", ctx.param("site"))
    reason = _reason(ctx, "site_reason_short", "closure reason is too short")
    ctx.require_status(site, ("active",), "site_not_active", "only an active site closes")
    ctx.require_zero(
        "SELECT COUNT(*) FROM workstation WHERE site = ? AND status != 'retired'",
        (site["id"],),
        "site_has_live_workstations",
        "site still has workstations that are not retired",
    )
    ctx.require_zero(
        "SELECT COUNT(*) FROM agent WHERE site = ? AND status != 'exited'",
        (site["id"],),
        "site_has_agents",
        "site still has agents who have not exited",
    )
    retired = ctx.tally(
        "SELECT COUNT(*) FROM workstation WHERE site = ? AND status = 'retired'", (site["id"],)
    )
    done = ctx.move("site", site["id"], "closed", reason)
    return {
        "site": done["code"],
        "name": done["name"],
        "status": done["status"],
        "capacity_seats": done["capacity_seats"],
        "retired_workstations": retired,
    }
