"""Facilities review reports: seat occupancy, assets, licences, orders.

Occupancy compares assigned workstations with declared seat capacity;
licence horizons compare expiry dates with the caller as-of date.
"""

from callline.reports_engine import report

report(
    "site_occupancy_review",
    "facilities",
    "Workstation occupancy per site",
    (
        "SELECT s.code AS site, s.name AS name, s.status AS status, s.capacity_seats "
        "AS capacity_seats, (SELECT COUNT(*) FROM workstation w WHERE w.site = s.id) "
        "AS workstations, (SELECT COUNT(*) FROM workstation w WHERE w.site = s.id AND "
        "w.status = 'assigned') AS assigned, (SELECT COUNT(*) FROM workstation w "
        "WHERE w.site = s.id AND w.status = 'available') AS available, (SELECT "
        "COUNT(*) FROM workstation w WHERE w.site = s.id AND w.status = 'assigned') * "
        "10000 / MAX(s.capacity_seats, 1) AS occupancy_bp FROM site s ORDER BY s.code"
    ),
)

report(
    "workstation_floor_review",
    "facilities",
    "Workstations by site and floor",
    (
        "SELECT s.code AS site, w.floor AS floor, COUNT(*) AS workstations, "
        "SUM(w.status = 'assigned') AS assigned, SUM(w.status = 'maintenance') AS "
        "maintenance, COUNT(DISTINCT w.agent) AS agents FROM workstation w JOIN site "
        "s ON s.id = w.site GROUP BY s.id, w.floor ORDER BY s.code, w.floor"
    ),
)

report(
    "headset_asset_review",
    "facilities",
    "Headset assets by model",
    (
        "SELECT model, COUNT(*) AS headsets, SUM(status = 'issued') AS issued, "
        "SUM(status = 'repair') AS in_repair, SUM(status = 'in_stock') AS in_stock, "
        "SUM(cost) AS total_cost, MAX(cost) AS dearest FROM headset_asset GROUP BY "
        "model ORDER BY model"
    ),
)

report(
    "software_licence_horizon_review",
    "facilities",
    "Software licences by expiry horizon",
    (
        "SELECT CASE WHEN expires_on < :as_of THEN 'expired' WHEN expires_on <= "
        "date(:as_of, '+30 days') THEN 'within_30d' WHEN expires_on <= date(:as_of, "
        "'+90 days') THEN 'within_90d' ELSE 'later' END AS horizon, COUNT(*) AS "
        "licences, SUM(seats) AS seats, SUM(annual_cost) AS annual_cost, "
        "MIN(expires_on) AS earliest_expiry FROM software_license WHERE status <> "
        "'cancelled' GROUP BY horizon ORDER BY earliest_expiry"
    ),
)

report(
    "vendor_spend_review",
    "facilities",
    "Purchase spend per vendor",
    (
        "SELECT v.code AS vendor, v.name AS name, v.status AS status, "
        "v.payment_terms_days AS payment_terms_days, (SELECT COUNT(*) FROM "
        "purchase_order p WHERE p.vendor = v.id) AS orders, (SELECT "
        "COALESCE(SUM(p.amount), 0) FROM purchase_order p WHERE p.vendor = v.id AND "
        "p.status <> 'cancelled') AS order_total, (SELECT COUNT(*) FROM "
        "software_license l WHERE l.vendor = v.id AND l.status = 'active') AS "
        "active_licences, (SELECT COALESCE(SUM(l.annual_cost), 0) FROM "
        "software_license l WHERE l.vendor = v.id AND l.status = 'active') AS "
        "licence_cost FROM vendor v ORDER BY v.code"
    ),
)

report(
    "purchase_order_pipeline_review",
    "facilities",
    "Purchase orders by status",
    (
        "SELECT status, COUNT(*) AS orders, SUM(amount) AS amount, COUNT(DISTINCT "
        "vendor) AS vendors, MIN(expected_on) AS earliest_expected, SUM(expected_on < "
        ":as_of) AS overdue_expected FROM purchase_order GROUP BY status ORDER BY "
        "status"
    ),
)

report(
    "agent_equipment_review",
    "facilities",
    "Equipment held per agent",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COUNT(*) FROM workstation w "
        "WHERE w.agent = a.id AND w.status = 'assigned') AS workstations, (SELECT "
        "COUNT(*) FROM headset_asset h WHERE h.agent = a.id AND h.status = 'issued') "
        "AS headsets, (SELECT COALESCE(SUM(h.cost), 0) FROM headset_asset h WHERE "
        "h.agent = a.id AND h.status = 'issued') AS headset_cost FROM agent a WHERE "
        "a.status = 'active' ORDER BY a.code"
    ),
)

report(
    "site_country_review",
    "facilities",
    "Sites and capacity by country",
    (
        "SELECT country, COUNT(*) AS sites, SUM(status = 'active') AS active_sites, "
        "SUM(capacity_seats) AS capacity_seats, MIN(opened_on) AS first_opened FROM "
        "site GROUP BY country ORDER BY country"
    ),
)
