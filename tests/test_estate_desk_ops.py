"""Exact-figure scenarios for estate desk depth.

Every report assertion is the whole ordered row list, hand-computed
from the shared estate book below; ratios are integer basis points
and money is integer cents. ``AS_OF`` is the bound clock for age and
expiry reports, so ages land on exact band edges. Action payloads
are exact dicts and refusals assert their stable code with every
record in the touched tables unchanged.
"""

from callline import actions_estate_desk, records, reports_estate_desk, reports_estate_supply
from callline.reports_engine import REPORTS
from harness import (
    act,
    assert_desk_registered,
    assert_reports_empty_quiet,
    expect_rows,
    refuse_action,
    report_result,
    status_of,
    walk_record,
)

REGISTERED = (actions_estate_desk, reports_estate_desk, reports_estate_supply)
AS_OF = "2026-06-01"

REPORT_NAMES = (
    "site_capacity_utilisation",
    "site_age_by_country",
    "workstation_floor_load",
    "workstation_agent_coverage",
    "workstation_maintenance_burden",
    "headset_stock_position",
    "headset_age_bands",
    "headset_agent_holdings",
    "headset_replacement_candidates",
    "agent_seating_coverage_by_site",
    "licence_expiry_risk",
    "licence_vendor_concentration",
    "licence_seat_economics",
    "vendor_terms_by_category",
    "vendor_spend_exposure",
    "purchase_order_ageing_bands",
    "purchase_order_delivery_risk",
    "purchase_order_cycle_by_vendor",
    "vendor_licence_renewal_load",
)
ASSIGN = "assign_workstation_guard"
RETIRE = "retire_headset_guard"
RENEW = "renew_software_license"
RECEIVE = "receive_purchase_order_guard"
CLOSE = "close_site_guard"
ACTION_NAMES = (ASSIGN, RETIRE, RENEW, RECEIVE, CLOSE)


PATHS = {
    "site": {"planned": (), "active": ("active",), "closed": ("active", "closed")},
    "agent": {
        "applicant": (),
        "training": ("training",),
        "active": ("training", "active"),
        "on_leave": ("training", "active", "on_leave"),
        "exited": ("training", "active", "on_leave", "exited"),
    },
    "workstation": {
        "available": (),
        "assigned": ("assigned",),
        "maintenance": ("maintenance",),
        "retired": ("assigned", "maintenance", "retired"),
    },
    "headset_asset": {
        "in_stock": (),
        "issued": ("issued",),
        "repair": ("repair",),
        "retired": ("issued", "repair", "retired"),
    },
    "vendor": {
        "prospect": (),
        "active": ("active",),
        "suspended": ("active", "suspended"),
        "terminated": ("active", "suspended", "terminated"),
    },
    "software_license": {
        "active": (),
        "expiring": ("expiring",),
        "cancelled": ("cancelled",),
        "expired": ("expiring", "expired"),
    },
    "purchase_order": {
        "draft": (),
        "approved": ("approved",),
        "cancelled": ("cancelled",),
        "received": ("approved", "received"),
        "invoiced": ("approved", "received", "invoiced"),
    },
}


def make(seeder, store, entity, status, **values):
    made = seeder.seed(entity, **values)
    walk_record(store, entity, made, *PATHS[entity][status])
    return made


def site(seeder, store, name, city, country, capacity, opened, status="active"):
    values = dict(name=name, city=city, country=country, capacity_seats=capacity, opened_on=opened)
    return make(seeder, store, "site", status, **values)


def agent(seeder, store, name, at=None, status="active"):
    values = dict(name=name, email=f"{name}@example.test", employee_no=name)
    return make(seeder, store, "agent", status, site=at["id"] if at else None, **values)


def seat(seeder, store, at, label, floor=None, holder=None, status="available"):
    values = dict(site=at["id"], label=label, floor=floor, agent=holder["id"] if holder else None)
    return make(seeder, store, "workstation", status, **values)


def headset(seeder, store, serial, model, cost, purchased, holder=None, status="in_stock"):
    values = dict(serial=serial, model=model, cost=cost, purchased_on=purchased)
    return make(
        seeder, store, "headset_asset", status, agent=holder["id"] if holder else None, **values
    )


def vendor(seeder, store, name, category, terms, status="active"):
    return make(
        seeder, store, "vendor", status, name=name, category=category, payment_terms_days=terms
    )


def licence(seeder, store, product, owner, seats, cost, expires, status="active"):
    values = dict(product=product, seats=seats, annual_cost=cost, expires_on=expires)
    return make(
        seeder, store, "software_license", status, vendor=owner["id"] if owner else None, **values
    )


def order(seeder, store, owner, description, amount, ordered, expected, status="approved"):
    values = dict(vendor=owner["id"], description=description, amount=amount)
    return make(
        seeder, store, "purchase_order", status, ordered_on=ordered, expected_on=expected, **values
    )


def estate_book(seeder, store):
    """Four sites, seven agents, and the supply book; figures derive from this."""
    north = site(seeder, store, "Northgate", "Cairo", "Egypt", 4, "2024-06-01")
    south = site(seeder, store, "Southport", "Giza", "Egypt", 2, "2025-06-01")
    site(seeder, store, "Westfield", "Leeds", "UK", 10, "2026-01-01", status="planned")
    old = site(seeder, store, "Oldtown", "Cairo", "Egypt", 5, "2023-06-01", status="closed")
    ana, ben = agent(seeder, store, "ana", north), agent(seeder, store, "ben", north)
    cy = agent(seeder, store, "cy", north, status="on_leave")
    dee = agent(seeder, store, "dee", south)
    agent(seeder, store, "eli", south)
    agent(seeder, store, "fay", None, status="applicant")
    gil = agent(seeder, store, "gil", old, status="exited")
    for label, floor, holder, status in (
        ("N1", "1", ana, "assigned"),
        ("N2", "1", None, "assigned"),
        ("N3", "2", ben, "available"),
        ("N4", "2", cy, "maintenance"),
        ("N5", None, gil, "retired"),
    ):
        seat(seeder, store, north, label, floor=floor, holder=holder, status=status)
    seat(seeder, store, south, "S1", floor="1", holder=dee, status="assigned")
    seat(seeder, store, south, "S2", floor="1")
    seat(seeder, store, old, "O1", floor="G", status="retired")
    for serial, model, cost, bought, holder, status in (
        ("HS-1", "Model A", 10000, "2022-06-01", ana, "issued"),
        ("HS-2", "Model A", 12000, "2025-06-01", ana, "issued"),
        ("HS-3", "Model A", 9000, "2026-01-01", None, "in_stock"),
        ("HS-4", "Model A", 8000, "2023-06-01", ben, "repair"),
        ("HS-5", "Model B", 20000, "2024-06-01", dee, "issued"),
        ("HS-6", "Model B", 5000, "2022-06-01", None, "retired"),
        ("HS-7", "Model B", 7000, "2025-12-01", ana, "in_stock"),
    ):
        headset(seeder, store, serial, model, cost, bought, holder=holder, status=status)
    acme = vendor(seeder, store, "Acme", "software", 30)
    globex = vendor(seeder, store, "Globex", "hardware", 45, status="suspended")
    initech = vendor(seeder, store, "Initech", "software", 60)
    umbrella = vendor(seeder, store, "Umbrella", "facilities", 15, status="prospect")
    vendor(seeder, store, "OldVendor", "hardware", 90, status="terminated")
    for product, owner, seats, cost, expires, status in (
        ("CRM Suite", acme, 40, 480000, "2026-06-20", "active"),
        ("CRM Suite", acme, 10, 150000, "2026-05-02", "expiring"),
        ("Dialer Pro", initech, 25, 250000, "2026-08-15", "active"),
        ("Dialer Pro", None, 5, 75000, "2027-06-01", "active"),
        ("Legacy Fax", globex, 2, 10000, "2025-01-01", "expired"),
        ("Old Chat", umbrella, 3, 9000, "2026-12-01", "cancelled"),
    ):
        licence(seeder, store, product, owner, seats, cost, expires, status=status)
    for owner, desc, amount, ordered, expected, status in (
        (acme, "headsets batch", 300000, "2026-05-20", "2026-06-10", "approved"),
        (acme, "licence true-up", 120000, "2026-04-01", "2026-05-01", "received"),
        (globex, "chairs", 80000, "2026-05-28", "2026-06-05", "draft"),
        (initech, "dialer seats", 200000, "2026-03-01", "2026-03-20", "invoiced"),
        (initech, "cancelled cables", 50000, "2026-02-01", "2026-02-10", "cancelled"),
        (umbrella, "cleaning", 60000, "2026-05-01", "2026-06-03", "approved"),
        (globex, "monitors", 90000, "2026-04-15", "2026-05-15", "approved"),
    ):
        order(seeder, store, owner, desc, amount, ordered, expected, status=status)


def test_estate_desk_registration(store):
    assert_desk_registered(REPORT_NAMES, ACTION_NAMES, "facilities")
    assert all("CAST(" not in REPORTS[name].sql.upper() for name in REPORT_NAMES)
    assert len(REPORT_NAMES) == 19 and len(ACTION_NAMES) == 5


def test_estate_reports_empty_quiet(store):
    banded = {
        "headset_age_bands": (
            "band headsets issued repair retired cost_cents share_bp",
            [(band, 0, 0, 0, 0, 0, 0) for band in ("0-364", "365-729", "730-1094", "1095+")],
        ),
        "purchase_order_ageing_bands": (
            "band orders amount_cents overdue_expected draft approved received share_bp",
            [(band, 0, 0, 0, 0, 0, 0, 0) for band in ("0-7", "8-30", "31-60", "61+")],
        ),
    }
    assert_reports_empty_quiet(store, REPORT_NAMES, AS_OF, banded)


def exact(store, name, alerts, columns, *rows):
    params = {"as_of": AS_OF} if "as_of" in REPORTS[name].params else {}
    result = report_result(store, name, **params)
    expect_rows(result, columns, *rows)
    assert result["alerts"] == alerts, name


def test_estate_site_workstation_reports_exact(store, seeder):
    estate_book(seeder, store)
    exact(
        store,
        "site_capacity_utilisation",
        1,
        "site city status capacity workstations assigned "
        "available maintenance retired fill_bp assigned_bp over_capacity",
        ("Northgate", "Cairo", "active", 4, 5, 2, 1, 1, 1, 12500, 5000, 1),
        ("Southport", "Giza", "active", 2, 2, 1, 1, 0, 0, 10000, 5000, 0),
        ("Oldtown", "Cairo", "closed", 5, 1, 0, 0, 0, 1, 2000, 0, 0),
        ("Westfield", "Leeds", "planned", 10, 0, 0, 0, 0, 0, 0, 0, 0),
    )
    exact(
        store,
        "site_age_by_country",
        1,
        "country sites active_sites planned_sites closed_sites "
        "capacity_seats avg_capacity_x10 earliest_opened oldest_site_days "
        "avg_age_days_x10 stale_planned",
        ("Egypt", 3, 2, 0, 1, 11, 36, "2023-06-01", 1096, 7303, 0),
        ("UK", 1, 0, 1, 0, 10, 100, "2026-01-01", 151, 1510, 1),
    )
    exact(
        store,
        "workstation_floor_load",
        1,
        "site floor workstations assigned available maintenance retired assigned_bp maintenance_bp",
        ("Northgate", "1", 2, 2, 0, 0, 0, 10000, 0),
        ("Northgate", "2", 2, 0, 1, 1, 0, 0, 5000),
        ("Northgate", "unfloored", 1, 0, 0, 0, 1, 0, 0),
        ("Oldtown", "G", 1, 0, 0, 0, 1, 0, 0),
        ("Southport", "1", 2, 1, 1, 0, 0, 5000, 0),
    )
    exact(
        store,
        "workstation_agent_coverage",
        1,
        "site workstations assigned_with_agent assigned_without_agent "
        "available_with_agent maintenance_with_agent retired_with_agent coverage_bp",
        ("Northgate", 5, 1, 1, 1, 1, 1, 5000),
        ("Oldtown", 1, 0, 0, 0, 0, 0, 0),
        ("Southport", 2, 1, 0, 0, 0, 0, 10000),
        ("Westfield", 0, 0, 0, 0, 0, 0, 0),
    )
    exact(
        store,
        "workstation_maintenance_burden",
        0,
        "site site_status workstations usable "
        "maintenance retired maintenance_bp retired_bp usable_bp",
        ("Northgate", "active", 5, 3, 1, 1, 2000, 2000, 6000),
        ("Oldtown", "closed", 1, 0, 0, 1, 0, 10000, 0),
        ("Southport", "active", 2, 2, 0, 0, 0, 0, 10000),
    )


def test_estate_headset_seating_reports_exact(store, seeder):
    estate_book(seeder, store)
    exact(
        store,
        "headset_stock_position",
        1,
        "model headsets in_stock issued repair retired stock_value_cents "
        "issued_value_cents total_cost_cents issued_bp repair_bp",
        ("Model A", 4, 1, 2, 1, 0, 9000, 22000, 39000, 5000, 2500),
        ("Model B", 3, 1, 1, 0, 1, 7000, 20000, 32000, 3333, 0),
    )
    exact(
        store,
        "headset_age_bands",
        1,
        "band headsets issued repair retired cost_cents share_bp",
        ("0-364", 2, 0, 0, 0, 16000, 2857),
        ("365-729", 1, 1, 0, 0, 12000, 1428),
        ("730-1094", 1, 1, 0, 0, 20000, 1428),
        ("1095+", 3, 1, 1, 1, 23000, 4285),
    )
    exact(
        store,
        "headset_agent_holdings",
        1,
        "agent holdings issued in_stock repair retired total_cost_cents oldest_age_days",
        ("ana", 3, 2, 1, 0, 0, 29000, 1461),
        ("ben", 1, 0, 0, 1, 0, 8000, 1096),
        ("dee", 1, 1, 0, 0, 0, 20000, 730),
    )
    exact(
        store,
        "headset_replacement_candidates",
        1,
        "serial model status age_days cost_cents holder",
        ("HS-1", "Model A", "issued", 1461, 10000, "ana"),
        ("HS-4", "Model A", "repair", 1096, 8000, "ben"),
    )
    exact(
        store,
        "agent_seating_coverage_by_site",
        2,
        "site site_status agents seated_agents unseated_agents seated_bp assigned_workstations",
        ("Northgate", "active", 3, 1, 2, 3333, 1),
        ("Southport", "active", 2, 1, 1, 5000, 1),
        ("Oldtown", "closed", 0, 0, 0, 0, 0),
        ("Westfield", "planned", 0, 0, 0, 0, 0),
    )


def test_estate_licence_vendor_reports_exact(store, seeder):
    estate_book(seeder, store)
    exact(
        store,
        "licence_expiry_risk",
        1,
        "product vendor status seats annual_cost_cents cost_per_seat_cents "
        "expires_on days_to_expiry overdue_days expiry_state",
        ("CRM Suite", "Acme", "expiring", 10, 150000, 15000, "2026-05-02", -30, 30, "past_expiry"),
        ("CRM Suite", "Acme", "active", 40, 480000, 12000, "2026-06-20", 19, 0, "within_30"),
        ("Dialer Pro", "Initech", "active", 25, 250000, 10000, "2026-08-15", 75, 0, "within_90"),
        ("Dialer Pro", "unassigned", "active", 5, 75000, 15000, "2027-06-01", 365, 0, "later"),
    )
    exact(
        store,
        "licence_vendor_concentration",
        1,
        "vendor licences active expiring expired cancelled live_seats "
        "live_cost_cents share_bp avg_live_cost_per_seat_cents",
        ("Acme", 2, 1, 1, 0, 0, 50, 630000, 6596, 12600),
        ("Initech", 1, 1, 0, 0, 0, 25, 250000, 2617, 10000),
        ("unassigned", 1, 1, 0, 0, 0, 5, 75000, 785, 15000),
        ("Globex", 1, 0, 0, 1, 0, 0, 0, 0, 0),
        ("Umbrella", 1, 0, 0, 0, 1, 0, 0, 0, 0),
    )
    exact(
        store,
        "licence_seat_economics",
        0,
        "product licences live_licences seats live_seats total_cost_cents "
        "live_cost_cents weighted_cost_per_seat_cents cheapest_live_per_seat_cents "
        "priciest_live_per_seat_cents expiring_seats",
        ("CRM Suite", 2, 2, 50, 50, 630000, 630000, 12600, 12000, 15000, 10),
        ("Dialer Pro", 2, 2, 30, 30, 325000, 325000, 10833, 10000, 15000, 0),
        ("Legacy Fax", 1, 0, 2, 0, 10000, 0, 0, 0, 0, 0),
        ("Old Chat", 1, 0, 3, 0, 9000, 0, 0, 0, 0, 0),
    )
    exact(
        store,
        "vendor_terms_by_category",
        1,
        "category vendors active suspended prospect terminated avg_terms_days_x10 "
        "max_terms_days min_terms_days active_bp",
        ("hardware", 2, 0, 1, 0, 1, 675, 90, 45, 0),
        ("software", 2, 2, 0, 0, 0, 450, 60, 30, 10000),
        ("facilities", 1, 0, 0, 1, 0, 150, 15, 15, 0),
    )
    exact(
        store,
        "vendor_spend_exposure",
        0,
        "vendor category status orders open_orders open_amount_cents "
        "invoiced_amount_cents cancelled_amount_cents total_amount_cents open_share_bp "
        "live_licence_cost_cents combined_exposure_cents",
        ("Acme", "software", "active", 2, 2, 420000, 0, 0, 420000, 10000, 630000, 1050000),
        ("Initech", "software", "active", 2, 0, 0, 200000, 50000, 250000, 0, 250000, 250000),
        ("Globex", "hardware", "suspended", 2, 1, 90000, 0, 0, 170000, 5294, 0, 90000),
        ("Umbrella", "facilities", "prospect", 1, 1, 60000, 0, 0, 60000, 10000, 0, 60000),
        ("OldVendor", "hardware", "terminated", 0, 0, 0, 0, 0, 0, 0, 0, 0),
    )


def test_estate_order_renewal_reports_exact(store, seeder):
    estate_book(seeder, store)
    exact(
        store,
        "purchase_order_ageing_bands",
        2,
        "band orders amount_cents overdue_expected draft approved received share_bp",
        ("0-7", 1, 80000, 0, 1, 0, 0, 2000),
        ("8-30", 1, 300000, 0, 0, 1, 0, 2000),
        ("31-60", 2, 150000, 1, 0, 2, 0, 4000),
        ("61+", 1, 120000, 1, 0, 0, 1, 2000),
    )
    exact(
        store,
        "purchase_order_delivery_risk",
        2,
        "code vendor description status amount_cents ordered_on expected_on "
        "lead_days days_to_expected overdue_days delivery_state",
        (
            "PUR-0002",
            "Acme",
            "licence true-up",
            "received",
            120000,
            "2026-04-01",
            "2026-05-01",
            30,
            -31,
            31,
            "overdue",
        ),
        (
            "PUR-0007",
            "Globex",
            "monitors",
            "approved",
            90000,
            "2026-04-15",
            "2026-05-15",
            30,
            -17,
            17,
            "overdue",
        ),
        (
            "PUR-0006",
            "Umbrella",
            "cleaning",
            "approved",
            60000,
            "2026-05-01",
            "2026-06-03",
            33,
            2,
            0,
            "due_within_7",
        ),
        (
            "PUR-0001",
            "Acme",
            "headsets batch",
            "approved",
            300000,
            "2026-05-20",
            "2026-06-10",
            21,
            9,
            0,
            "on_track",
        ),
    )
    exact(
        store,
        "purchase_order_cycle_by_vendor",
        1,
        "vendor orders draft approved received invoiced cancelled "
        "avg_lead_days_x10 fulfil_bp cancelled_bp total_amount_cents",
        ("Initech", 2, 0, 0, 0, 1, 1, 140, 10000, 5000, 250000),
        ("Acme", 2, 0, 1, 1, 0, 0, 255, 5000, 0, 420000),
        ("Globex", 2, 1, 1, 0, 0, 0, 190, 0, 0, 170000),
        ("Umbrella", 1, 0, 1, 0, 0, 0, 330, 0, 0, 60000),
    )
    exact(
        store,
        "vendor_licence_renewal_load",
        1,
        "vendor live_licences past_due due_within_30 due_31_to_90 seats_at_risk "
        "cost_at_risk_cents earliest_expiry max_days_overdue",
        ("Acme", 2, 1, 1, 0, 50, 630000, "2026-05-02", 30),
        ("Initech", 1, 0, 0, 1, 25, 250000, "2026-08-15", 0),
        ("unassigned", 1, 0, 0, 0, 0, 0, "2027-06-01", 0),
    )


def snapshot(store, *tables):
    return {
        table: [tuple(row) for row in store.conn.execute(f"SELECT * FROM {table} ORDER BY id")]
        for table in tables
    }


def refuse_all(store, name, tables, cases):
    before = snapshot(store, *tables)
    for code, params in cases:
        refuse_action(store, code, name, **params)
        assert snapshot(store, *tables) == before, code


def test_assign_workstation_guard(store, seeder):
    north = site(seeder, store, "Northgate", "Cairo", "Egypt", 4, "2024-06-01")
    ana = agent(seeder, store, "ana", north)
    free = seat(seeder, store, north, "N1", floor="1")
    result = act(
        store, ASSIGN, workstation=free["code"], agent=ana["code"], reason="new starter seat"
    )
    assert result == {
        "workstation": free["code"],
        "label": "N1",
        "site": north["code"],
        "agent": ana["code"],
        "status": "assigned",
    }
    assert status_of(store, "workstation", free["code"]) == "assigned"
    assert records.get_record(store, "workstation", free["code"])["agent"] == ana["id"]
    floater = agent(seeder, store, "flo", None)
    spare = seat(seeder, store, north, "N2", floor="1")
    seated = act(
        store,
        ASSIGN,
        workstation=spare["code"],
        agent=floater["code"],
        reason="floater covering north",
    )
    assert seated["status"] == "assigned" and seated["agent"] == floater["code"]


def test_assign_workstation_refusals_unchanged(store, seeder):
    north = site(seeder, store, "Northgate", "Cairo", "Egypt", 4, "2024-06-01")
    south = site(seeder, store, "Southport", "Giza", "Egypt", 2, "2025-06-01")
    ana = agent(seeder, store, "ana", north)
    ben = agent(seeder, store, "ben", north, status="on_leave")
    dee = agent(seeder, store, "dee", south)
    eli = agent(seeder, store, "eli", north)
    free = seat(seeder, store, north, "N1", floor="1")
    taken = seat(seeder, store, north, "N2", floor="1", holder=eli, status="assigned")
    spare = seat(seeder, store, north, "N3", floor="2")
    reason = "documented seating move"
    cases = (
        (
            "workstation_reason_short",
            dict(workstation=free["code"], agent=ana["code"], reason="short"),
        ),
        (
            "workstation_not_available",
            dict(workstation=taken["code"], agent=ana["code"], reason=reason),
        ),
        ("agent_not_active", dict(workstation=free["code"], agent=ben["code"], reason=reason)),
        ("agent_site_mismatch", dict(workstation=free["code"], agent=dee["code"], reason=reason)),
        ("agent_already_seated", dict(workstation=spare["code"], agent=eli["code"], reason=reason)),
    )
    refuse_all(store, ASSIGN, ("workstation", "agent", "site"), cases)
    assert status_of(store, "workstation", free["code"]) == "available"


def test_retire_headset_guard(store, seeder):
    old = headset(seeder, store, "HS-1", "Model A", 10000, "2024-06-01")
    result = act(store, RETIRE, headset=old["code"], as_of=AS_OF, reason="past service life")
    assert result == {
        "headset": old["code"],
        "serial": "HS-1",
        "model": "Model A",
        "status": "retired",
        "age_days": 730,
        "cost_cents": 10000,
    }
    assert status_of(store, "headset_asset", old["code"]) == "retired"
    broken = headset(seeder, store, "HS-2", "Model B", 8000, "2023-06-01", status="repair")
    done = act(store, RETIRE, headset=broken["code"], as_of=AS_OF, reason="repair not economic")
    assert done["status"] == "retired" and done["age_days"] == 1096 and done["cost_cents"] == 8000


def test_retire_headset_refusals_unchanged(store, seeder):
    ana = agent(seeder, store, "ana", None)
    issued = headset(
        seeder, store, "HS-1", "Model A", 10000, "2022-06-01", holder=ana, status="issued"
    )
    held = headset(seeder, store, "HS-2", "Model A", 9000, "2022-06-01", holder=ana)
    fresh = headset(seeder, store, "HS-3", "Model B", 12000, "2025-06-01")
    gone = headset(seeder, store, "HS-4", "Model B", 5000, "2022-06-01", status="retired")
    reason = "past service life"
    cases = (
        ("headset_reason_short", dict(headset=fresh["code"], as_of=AS_OF, reason="short")),
        ("headset_not_retireable", dict(headset=issued["code"], as_of=AS_OF, reason=reason)),
        ("headset_not_retireable", dict(headset=gone["code"], as_of=AS_OF, reason=reason)),
        ("headset_still_assigned", dict(headset=held["code"], as_of=AS_OF, reason=reason)),
        ("headset_bad_date", dict(headset=fresh["code"], as_of="not-a-date", reason=reason)),
        ("headset_too_new_to_retire", dict(headset=fresh["code"], as_of=AS_OF, reason=reason)),
    )
    refuse_all(store, RETIRE, ("headset_asset", "agent"), cases)
    assert status_of(store, "headset_asset", fresh["code"]) == "in_stock"


def test_renew_software_license(store, seeder):
    acme = vendor(seeder, store, "Acme", "software", 30)
    made = licence(seeder, store, "CRM Suite", acme, 40, 480000, "2026-06-20")
    result = act(
        store,
        RENEW,
        license=made["code"],
        as_of=AS_OF,
        new_expires_on="2027-06-20",
        annual_cost=504000,
    )
    successor = records.get_record(store, "software_license", result["successor"])
    assert result == {
        "license": made["code"],
        "successor": successor["code"],
        "product": "CRM Suite",
        "seats": 40,
        "status": "expiring",
        "successor_status": "active",
        "expires_on": "2027-06-20",
        "days_left": 19,
    }
    assert status_of(store, "software_license", made["code"]) == "expiring"
    assert successor["vendor"] == acme["id"] and successor["annual_cost"] == 504000
    assert successor["seats"] == 40 and successor["expires_on"] == "2027-06-20"
    orphan = licence(seeder, store, "Dialer Pro", None, 5, 75000, "2026-08-30", status="expiring")
    done = act(
        store,
        RENEW,
        license=orphan["code"],
        as_of=AS_OF,
        new_expires_on="2027-08-30",
        annual_cost=80000,
    )
    assert done["status"] == "expiring" and done["days_left"] == 90 and done["seats"] == 5


def test_renew_software_license_refusals_unchanged(store, seeder):
    acme = vendor(seeder, store, "Acme", "software", 30)
    globex = vendor(seeder, store, "Globex", "hardware", 45, status="suspended")
    soon = licence(seeder, store, "CRM Suite", acme, 40, 480000, "2026-06-20")
    far = licence(seeder, store, "Dialer Pro", acme, 25, 250000, "2027-06-01")
    past = licence(seeder, store, "Old CRM", acme, 10, 150000, "2026-05-02")
    dead = licence(seeder, store, "Legacy Fax", acme, 2, 10000, "2026-06-20", status="expired")
    cut = licence(seeder, store, "Old Chat", acme, 3, 9000, "2026-06-20", status="cancelled")
    risky = licence(seeder, store, "Risky Tool", globex, 4, 40000, "2026-06-20")
    terms = dict(as_of=AS_OF, new_expires_on="2027-06-20", annual_cost=504000)
    cases = (
        ("licence_not_renewable", dict(license=dead["code"], **terms)),
        ("licence_not_renewable", dict(license=cut["code"], **terms)),
        ("licence_outside_renewal_window", dict(license=far["code"], **terms)),
        ("licence_outside_renewal_window", dict(license=past["code"], **terms)),
        (
            "licence_expiry_not_extended",
            dict(license=soon["code"], **{**terms, "new_expires_on": "2026-06-20"}),
        ),
        ("licence_cost_not_positive", dict(license=soon["code"], **{**terms, "annual_cost": 0})),
        ("licence_bad_date", dict(license=soon["code"], **{**terms, "as_of": "not-a-date"})),
        ("licence_vendor_not_active", dict(license=risky["code"], **terms)),
    )
    refuse_all(store, RENEW, ("software_license", "vendor"), cases)
    assert status_of(store, "software_license", soon["code"]) == "active"


def test_receive_purchase_order_guard(store, seeder):
    acme = vendor(seeder, store, "Acme", "software", 30)
    made = order(seeder, store, acme, "headsets batch", 300000, "2026-05-20", "2026-06-10")
    result = act(
        store,
        RECEIVE,
        order=made["code"],
        received_on="2026-06-12",
        reason="delivered to northgate",
    )
    assert result == {
        "order": made["code"],
        "vendor": acme["code"],
        "status": "received",
        "amount_cents": 300000,
        "lead_days": 23,
        "late_days": 2,
    }
    assert status_of(store, "purchase_order", made["code"]) == "received"
    early = order(seeder, store, acme, "chairs", 80000, "2026-05-28", "2026-06-05")
    done = act(
        store, RECEIVE, order=early["code"], received_on="2026-06-01", reason="delivered early"
    )
    assert done["lead_days"] == 4 and done["late_days"] == 0 and done["amount_cents"] == 80000


def test_receive_purchase_order_refusals_unchanged(store, seeder):
    acme = vendor(seeder, store, "Acme", "software", 30)
    globex = vendor(seeder, store, "Globex", "hardware", 45, status="suspended")
    made = order(seeder, store, acme, "headsets batch", 300000, "2026-05-20", "2026-06-10")
    draft = order(seeder, store, acme, "chairs", 80000, "2026-05-28", "2026-06-05", status="draft")
    done = order(
        seeder, store, acme, "monitors", 90000, "2026-04-15", "2026-05-15", status="received"
    )
    risky = order(seeder, store, globex, "servers", 500000, "2026-05-01", "2026-06-01")
    free = order(seeder, store, acme, "samples", 0, "2026-05-01", "2026-06-01")
    reason = "delivered to northgate"
    cases = (
        ("order_reason_short", dict(order=made["code"], received_on="2026-06-10", reason="short")),
        ("order_not_approved", dict(order=draft["code"], received_on="2026-06-05", reason=reason)),
        ("order_not_approved", dict(order=done["code"], received_on="2026-05-15", reason=reason)),
        (
            "order_vendor_not_active",
            dict(order=risky["code"], received_on="2026-06-01", reason=reason),
        ),
        (
            "order_received_before_ordered",
            dict(order=made["code"], received_on="2026-05-19", reason=reason),
        ),
        ("order_bad_date", dict(order=made["code"], received_on="not-a-date", reason=reason)),
        (
            "order_amount_not_positive",
            dict(order=free["code"], received_on="2026-06-01", reason=reason),
        ),
    )
    refuse_all(store, RECEIVE, ("purchase_order", "vendor"), cases)
    assert status_of(store, "purchase_order", made["code"]) == "approved"


def test_close_site_guard(store, seeder):
    old = site(seeder, store, "Oldtown", "Cairo", "Egypt", 5, "2023-06-01")
    seat(seeder, store, old, "O1", floor="G", status="retired")
    seat(seeder, store, old, "O2", floor="G", status="retired")
    agent(seeder, store, "gil", old, status="exited")
    result = act(store, CLOSE, site=old["code"], reason="lease ended, estate exited")
    assert result == {
        "site": old["code"],
        "name": "Oldtown",
        "status": "closed",
        "capacity_seats": 5,
        "retired_workstations": 2,
    }
    assert status_of(store, "site", old["code"]) == "closed"
    empty = site(seeder, store, "Emptyfield", "Leeds", "UK", 3, "2025-01-01")
    done = act(store, CLOSE, site=empty["code"], reason="never occupied, lease surrendered")
    assert done["status"] == "closed" and done["retired_workstations"] == 0


def test_close_site_refusals_unchanged(store, seeder):
    planned = site(seeder, store, "Westfield", "Leeds", "UK", 10, "2026-01-01", status="planned")
    closed = site(seeder, store, "Oldtown", "Cairo", "Egypt", 5, "2023-06-01", status="closed")
    busy = site(seeder, store, "Northgate", "Cairo", "Egypt", 4, "2024-06-01")
    seat(seeder, store, busy, "N1", floor="1")
    fixing = site(seeder, store, "Southport", "Giza", "Egypt", 2, "2025-06-01")
    seat(seeder, store, fixing, "S1", floor="1", status="maintenance")
    staffed = site(seeder, store, "Eastgate", "Cairo", "Egypt", 6, "2024-01-01")
    seat(seeder, store, staffed, "E1", floor="1", status="retired")
    agent(seeder, store, "ana", staffed)
    leaving = site(seeder, store, "Harbour", "Alexandria", "Egypt", 6, "2024-01-01")
    agent(seeder, store, "ben", leaving, status="on_leave")
    hiring = site(seeder, store, "Depot", "Cairo", "Egypt", 6, "2024-01-01")
    agent(seeder, store, "cy", hiring, status="applicant")
    reason = "lease ended, estate exited"
    cases = (
        ("site_reason_short", dict(site=busy["code"], reason="short")),
        ("site_not_active", dict(site=planned["code"], reason=reason)),
        ("site_not_active", dict(site=closed["code"], reason=reason)),
        ("site_has_live_workstations", dict(site=busy["code"], reason=reason)),
        ("site_has_live_workstations", dict(site=fixing["code"], reason=reason)),
        ("site_has_agents", dict(site=staffed["code"], reason=reason)),
        ("site_has_agents", dict(site=leaving["code"], reason=reason)),
        ("site_has_agents", dict(site=hiring["code"], reason=reason)),
    )
    refuse_all(store, CLOSE, ("site", "workstation", "agent"), cases)
    assert status_of(store, "site", busy["code"]) == "active"
