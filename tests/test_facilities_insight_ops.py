"""Exact-figure scenarios for facilities insight reports and actions."""

import callline.actions_facilities_insight
import callline.reports_facilities_insight  # noqa: F401  (registers both)
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    exact,
    named_agent,
    refusals,
    report_result,
    row_tuples,
    status_of,
    walk_record,
)

AS_OF = "2026-02-15"
REPORT_NAMES = [
    "site_country_capacity_mix",
    "workstation_floor_status_matrix",
    "headset_model_value_age",
    "licence_renewal_horizon_by_product",
    "vendor_category_exposure",
    "purchase_order_vendor_month",
    "site_opening_cohort",
    "purchase_order_expected_horizon",
]
ACTION_NAMES = [
    "suspend_vendor_guard",
    "cancel_purchase_order_guard",
    "expire_software_license_guard",
    "release_workstation_guard",
]


def scenario(store, seeder):
    north = seeder.seed(
        "site",
        name="North",
        city="Leeds",
        country="GB",
        capacity_seats=10,
        opened_on="2024-01-01",
    )
    walk_record(store, "site", north, "active")
    south = seeder.seed(
        "site",
        name="South",
        city="Cork",
        country="IE",
        capacity_seats=5,
        opened_on="2025-01-01",
    )
    maya = named_agent(seeder, "Maya")
    walk_record(store, "agent", maya, "training", "active")
    seats = []
    for site, label, floor, status, agent in [
        (north, "A1", "1", "assigned", maya["id"]),
        (north, "A2", "1", "maintenance", None),
        (north, "B1", "2", "available", None),
        (south, "C1", None, "available", None),
    ]:
        values = {"site": site["id"], "label": label}
        if floor is not None:
            values["floor"] = floor
        if agent is not None:
            values["agent"] = agent
        seat = seeder.seed("workstation", **values)
        if status != "available":
            walk_record(store, "workstation", seat, status)
        seats.append(seat)
    for serial, model, status, purchased, cost in [
        ("H1", "Pro", "issued", "2024-01-01", 20000),
        ("H2", "Pro", "repair", "2025-01-01", 20000),
        ("H3", "Lite", "in_stock", "2025-06-01", 8000),
    ]:
        values = {
            "serial": serial,
            "model": model,
            "purchased_on": purchased,
            "cost": cost,
        }
        if status == "issued":
            values["agent"] = maya["id"]
        headset = seeder.seed("headset_asset", **values)
        if status != "in_stock":
            walk_record(store, "headset_asset", headset, status)
    vendor = seeder.seed("vendor", name="Acme", category="software", payment_terms_days=30)
    walk_record(store, "vendor", vendor, "active")
    other = seeder.seed("vendor", name="Parts", category="hardware", payment_terms_days=14)
    walk_record(store, "vendor", other, "active", "suspended")
    licences = []
    for product, seats_count, cost, expires, vend in [
        ("CRM", 20, 120000, "2026-03-01", vendor["id"]),
        ("CRM", 5, 30000, "2026-12-01", vendor["id"]),
        ("Dialler", 10, 60000, "2026-01-01", None),
    ]:
        values = {
            "product": product,
            "seats": seats_count,
            "annual_cost": cost,
            "expires_on": expires,
        }
        if vend is not None:
            values["vendor"] = vend
        licences.append(seeder.seed("software_license", **values))
    orders = []
    for vend, amount, ordered, expected, status in [
        (vendor, 50000, "2026-01-10", "2026-02-20", "approved"),
        (vendor, 20000, "2026-02-01", "2026-02-10", "draft"),
        (other, 9000, "2026-01-05", "2026-01-20", "received"),
    ]:
        order = seeder.seed(
            "purchase_order",
            vendor=vend["id"],
            description="kit",
            amount=amount,
            ordered_on=ordered,
            expected_on=expected,
        )
        if status == "approved":
            walk_record(store, "purchase_order", order, "approved")
        elif status == "received":
            walk_record(store, "purchase_order", order, "approved", "received")
        orders.append(order)
    return {
        "north": north,
        "south": south,
        "maya": maya,
        "seats": seats,
        "vendor": vendor,
        "other": other,
        "licences": licences,
        "orders": orders,
    }


def test_facilities_insight_registration_and_empty_quiet(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "facilities")
    assert len(REPORT_NAMES) == 8 and len(ACTION_NAMES) == 4
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF)


def test_facilities_insight_reports_exact(store, seeder):
    scenario(store, seeder)
    country = report_result(store, "site_country_capacity_mix")
    keys = (
        "country sites capacity_seats active_sites planned_sites workstations "
        "assigned_workstations maintenance_workstations seat_coverage_bp"
    )
    assert row_tuples(country, keys) == [
        ("GB", 1, 10, 1, 0, 3, 1, 1, 3000),
        ("IE", 1, 5, 0, 1, 1, 0, 0, 2000),
    ]
    floors = report_result(store, "workstation_floor_status_matrix")
    keys = "site floor workstations available assigned maintenance retired with_agent assigned_bp"
    assert row_tuples(floors, keys) == [
        ("North", "1", 2, 0, 1, 1, 0, 1, 5000),
        ("North", "2", 1, 1, 0, 0, 0, 0, 0),
        ("South", "unassigned-floor", 1, 1, 0, 0, 0, 0, 0),
    ]
    headsets = report_result(store, "headset_model_value_age")
    keys = (
        "model headsets in_stock issued repair retired total_cost_cents "
        "live_cost_cents earliest_purchase latest_purchase issued_bp"
    )
    assert row_tuples(headsets, keys) == [
        ("Pro", 2, 0, 1, 1, 0, 40000, 40000, "2024-01-01", "2025-01-01", 5000),
        ("Lite", 1, 1, 0, 0, 0, 8000, 8000, "2025-06-01", "2025-06-01", 0),
    ]
    horizon = report_result(store, "licence_renewal_horizon_by_product", as_of=AS_OF)
    keys = "product horizon licences seats annual_cost_cents earliest_expiry without_vendor"
    assert row_tuples(horizon, keys) == [
        ("Dialler", "overdue", 1, 10, 60000, "2026-01-01", 1),
        ("CRM", "due_30d", 1, 20, 120000, "2026-03-01", 0),
        ("CRM", "later", 1, 5, 30000, "2026-12-01", 0),
    ]
    exposure = report_result(store, "vendor_category_exposure")
    keys = (
        "category vendors active_vendors suspended_vendors avg_terms_days_x100 "
        "open_orders open_order_cents live_licence_seats"
    )
    assert row_tuples(exposure, keys) == [
        ("software", 1, 1, 0, 3000, 2, 70000, 25),
        ("hardware", 1, 0, 1, 1400, 0, 0, 0),
    ]
    months = report_result(store, "purchase_order_vendor_month", as_of=AS_OF)
    keys = (
        "vendor ordered_month orders amount_cents open_orders fulfilled_orders "
        "cancelled_orders overdue_open earliest_expected_on"
    )
    assert row_tuples(months, keys) == [
        ("Acme", "2026-01", 1, 50000, 1, 0, 0, 0, "2026-02-20"),
        ("Parts", "2026-01", 1, 9000, 0, 1, 0, 0, "2026-01-20"),
        ("Acme", "2026-02", 1, 20000, 1, 0, 0, 1, "2026-02-10"),
    ]
    cohort = report_result(store, "site_opening_cohort")
    keys = (
        "opened_year sites capacity_seats active_sites planned_sites closed_sites "
        "countries avg_capacity_x100"
    )
    assert row_tuples(cohort, keys) == [
        ("2024", 1, 10, 1, 0, 0, 1, 1000),
        ("2025", 1, 5, 0, 1, 0, 1, 500),
    ]
    expected = report_result(store, "purchase_order_expected_horizon", as_of=AS_OF)
    keys = (
        "horizon orders amount_cents draft_orders approved_orders vendors "
        "earliest_expected_on share_bp"
    )
    assert row_tuples(expected, keys) == [
        ("overdue", 1, 20000, 1, 0, 1, "2026-02-10", 5000),
        ("due_7d", 1, 50000, 0, 1, 1, "2026-02-20", 5000),
    ]


def test_facilities_insight_actions_exact_and_refusals(store, seeder):
    seeded = scenario(store, seeder)
    vendor = seeded["vendor"]
    refusals(
        store,
        "suspend_vendor_guard",
        ("vendor_has_open_orders", {"vendor": vendor["code"], "reason": "service failures"}),
        ("vendor_not_active", {"vendor": seeded["other"]["code"], "reason": "service failures"}),
    )
    draft = seeded["orders"][1]
    result = act(
        store,
        "cancel_purchase_order_guard",
        order=draft["code"],
        decided_on="2026-02-05",
        reason="no longer required",
    )
    exact(
        result,
        order=draft["code"],
        status="cancelled",
        vendor=vendor["code"],
        amount_cents=20000,
        days_to_expected=5,
    )
    approved = seeded["orders"][0]
    refusals(
        store,
        "cancel_purchase_order_guard",
        (
            "order_cancelled_after_expected",
            {"order": approved["code"], "decided_on": "2026-02-21", "reason": "no longer required"},
        ),
        (
            "order_not_cancellable",
            {"order": draft["code"], "decided_on": "2026-02-05", "reason": "no longer required"},
        ),
    )
    act(
        store,
        "cancel_purchase_order_guard",
        order=approved["code"],
        decided_on="2026-02-15",
        reason="budget withdrawn",
    )
    result = act(store, "suspend_vendor_guard", vendor=vendor["code"], reason="service failures")
    exact(
        result,
        vendor=vendor["code"],
        name="Acme",
        category="software",
        status="suspended",
        live_licences=2,
    )
    dialler = seeded["licences"][2]
    result = act(
        store,
        "expire_software_license_guard",
        license=dialler["code"],
        as_of=AS_OF,
        reason="contract ended",
    )
    exact(
        result,
        license=dialler["code"],
        product="Dialler",
        seats=10,
        status="expired",
        days_past_expiry=45,
        successors=0,
    )
    refusals(
        store,
        "expire_software_license_guard",
        (
            "licence_not_yet_expired",
            {"license": seeded["licences"][0]["code"], "as_of": AS_OF, "reason": "contract ended"},
        ),
        (
            "licence_not_expirable",
            {"license": dialler["code"], "as_of": AS_OF, "reason": "contract ended"},
        ),
    )
    seat = seeded["seats"][0]
    result = act(
        store, "release_workstation_guard", workstation=seat["code"], reason="agent relocated"
    )
    exact(
        result,
        workstation=seat["code"],
        label="A1",
        status="available",
        site=seeded["north"]["code"],
        released_agent=seeded["maya"]["code"],
    )
    refusals(
        store,
        "release_workstation_guard",
        ("workstation_not_assigned", {"workstation": seat["code"], "reason": "agent relocated"}),
    )
    assert status_of(store, "workstation", seat["code"]) == "available"
