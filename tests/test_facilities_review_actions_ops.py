"""Facilities review action tests: exact results and refusals."""

from __future__ import annotations

from harness import act, exact, move_record, refuse_action, status_of


def seed_facilities(store, seeder):
    site = seeder.seed(
        "site",
        name="North",
        city="Leeds",
        country="UK",
        capacity_seats=10,
        opened_on="2020-01-06",
    )
    move_record(store, "site", site, "active")
    agent = seeder.seed("agent", name="Ann", email="ann@example.test", employee_no="E-ANN")
    attached = seeder.seed(
        "workstation", site=site["id"], label="N-01", agent=agent["id"], floor="1"
    )
    spare = seeder.seed("workstation", site=site["id"], label="N-02", floor="1")
    for workstation in (attached, spare):
        move_record(store, "workstation", workstation, "assigned")
        move_record(store, "workstation", workstation, "maintenance")
    vendor = seeder.seed(
        "vendor",
        name="SoftCo",
        category="software",
        contact_email="sales@soft.example",
        payment_terms_days=45,
    )
    small = seeder.seed(
        "software_license",
        product="Legacy",
        vendor=vendor["id"],
        seats=5,
        annual_cost=10000,
        expires_on="2026-12-31",
    )
    large = seeder.seed(
        "software_license",
        product="CRM",
        vendor=vendor["id"],
        seats=50,
        annual_cost=120000,
        expires_on="2026-12-31",
    )
    return attached, spare, small, large


def test_retire_workstation_review_guard(store, seeder):
    attached, spare, _small, _large = seed_facilities(store, seeder)
    refuse_action(
        store,
        "workstation_agent_attached",
        "retire_workstation_review_guard",
        workstation=attached["code"],
        reason="hardware beyond repair",
    )
    result = act(
        store,
        "retire_workstation_review_guard",
        workstation=spare["code"],
        reason="hardware beyond repair",
    )
    exact(result, workstation=spare["code"], status="retired", label="N-02")
    assert status_of(store, "workstation", spare["code"]) == "retired"


def test_cancel_licence_review_guard(store, seeder):
    _attached, _spare, small, large = seed_facilities(store, seeder)
    refuse_action(
        store,
        "licence_seats_above_threshold",
        "cancel_licence_review_guard",
        software_license=large["code"],
        max_seats=10,
        reason="tool replaced this quarter",
    )
    result = act(
        store,
        "cancel_licence_review_guard",
        software_license=small["code"],
        max_seats=10,
        reason="tool replaced this quarter",
    )
    exact(result, software_license=small["code"], status="cancelled", seats=5)
