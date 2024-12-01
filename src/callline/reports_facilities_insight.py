"""Report declarations: facilities insight depth.

Second-order estate views: country capacity, floor status, headset
model value, licence renewal horizons, vendor exposure, order timing,
and site cohorts. Money stays in integer cents and shares in basis
points; time-dependent views take ``as_of`` as a bound parameter.
"""

from callline.reports_engine import report

report(
    "site_country_capacity_mix",
    "facilities",
    "Site capacity and seat state by country",
    (
        "WITH sites AS (SELECT country, COUNT(*) AS sites, "
        "SUM(capacity_seats) AS capacity_seats, "
        "SUM(status = 'active') AS active_sites, "
        "SUM(status = 'planned') AS planned_sites FROM site GROUP BY country), "
        "seats AS (SELECT s.country AS country, COUNT(w.id) AS workstations, "
        "COALESCE(SUM(w.status = 'assigned'), 0) AS assigned_workstations, "
        "COALESCE(SUM(w.status = 'maintenance'), 0) AS maintenance_workstations "
        "FROM site s LEFT JOIN workstation w ON w.site = s.id GROUP BY s.country) "
        "SELECT sites.country AS country, sites.sites AS sites, "
        "sites.capacity_seats AS capacity_seats, sites.active_sites AS active_sites, "
        "sites.planned_sites AS planned_sites, seats.workstations AS workstations, "
        "seats.assigned_workstations AS assigned_workstations, "
        "seats.maintenance_workstations AS maintenance_workstations, "
        "seats.workstations * 10000 / MAX(sites.capacity_seats, 1) AS seat_coverage_bp "
        "FROM sites JOIN seats ON seats.country = sites.country "
        "ORDER BY sites.capacity_seats DESC, sites.country"
    ),
    alert=("maintenance_workstations", 3),
)

report(
    "workstation_floor_status_matrix",
    "facilities",
    "Workstation status by site and floor",
    (
        "SELECT s.name AS site, COALESCE(w.floor, 'unassigned-floor') AS floor, "
        "COUNT(*) AS workstations, SUM(w.status = 'available') AS available, "
        "SUM(w.status = 'assigned') AS assigned, "
        "SUM(w.status = 'maintenance') AS maintenance, "
        "SUM(w.status = 'retired') AS retired, "
        "SUM(w.agent IS NOT NULL) AS with_agent, "
        "SUM(w.status = 'assigned') * 10000 / COUNT(*) AS assigned_bp "
        "FROM workstation w JOIN site s ON s.id = w.site "
        "GROUP BY s.name, w.floor ORDER BY s.name, floor"
    ),
    alert=("maintenance", 2),
)

report(
    "headset_model_value_age",
    "facilities",
    "Headset holdings and replacement value by model",
    (
        "SELECT model, COUNT(*) AS headsets, SUM(status = 'in_stock') AS in_stock, "
        "SUM(status = 'issued') AS issued, SUM(status = 'repair') AS repair, "
        "SUM(status = 'retired') AS retired, SUM(cost) AS total_cost_cents, "
        "SUM(CASE WHEN status != 'retired' THEN cost ELSE 0 END) AS live_cost_cents, "
        "MIN(purchased_on) AS earliest_purchase, MAX(purchased_on) AS latest_purchase, "
        "SUM(status = 'issued') * 10000 / COUNT(*) AS issued_bp "
        "FROM headset_asset GROUP BY model ORDER BY live_cost_cents DESC, model"
    ),
    alert=("repair", 2),
)

report(
    "licence_renewal_horizon_by_product",
    "facilities",
    "Licence seats and cost by product renewal horizon",
    (
        "SELECT product, CASE WHEN status IN ('expired','cancelled') THEN status "
        "WHEN expires_on < :as_of THEN 'overdue' "
        "WHEN expires_on <= date(:as_of, '+30 days') THEN 'due_30d' "
        "WHEN expires_on <= date(:as_of, '+90 days') THEN 'due_90d' ELSE 'later' END "
        "AS horizon, COUNT(*) AS licences, SUM(seats) AS seats, "
        "SUM(annual_cost) AS annual_cost_cents, MIN(expires_on) AS earliest_expiry, "
        "SUM(vendor IS NULL) AS without_vendor "
        "FROM software_license GROUP BY product, horizon "
        "ORDER BY earliest_expiry, product, horizon"
    ),
    alert=("without_vendor", 0),
)

report(
    "vendor_category_exposure",
    "facilities",
    "Vendor terms, orders, and licences by category",
    (
        "SELECT v.category AS category, COUNT(DISTINCT v.id) AS vendors, "
        "COUNT(DISTINCT CASE WHEN v.status = 'active' THEN v.id END) AS active_vendors, "
        "COUNT(DISTINCT CASE WHEN v.status = 'suspended' THEN v.id END) AS suspended_vendors, "
        "SUM(v.payment_terms_days) * 100 / COUNT(DISTINCT v.id) AS avg_terms_days_x100, "
        "(SELECT COUNT(*) FROM purchase_order p JOIN vendor pv ON pv.id = p.vendor "
        "WHERE pv.category = v.category AND p.status IN ('draft','approved')) AS open_orders, "
        "(SELECT COALESCE(SUM(p.amount), 0) FROM purchase_order p "
        "JOIN vendor pv ON pv.id = p.vendor WHERE pv.category = v.category "
        "AND p.status IN ('draft','approved')) AS open_order_cents, "
        "(SELECT COALESCE(SUM(l.seats), 0) FROM software_license l "
        "JOIN vendor lv ON lv.id = l.vendor WHERE lv.category = v.category "
        "AND l.status IN ('active','expiring')) AS live_licence_seats "
        "FROM vendor v GROUP BY v.category ORDER BY open_order_cents DESC, v.category"
    ),
    alert=("suspended_vendors", 0),
)

report(
    "purchase_order_vendor_month",
    "facilities",
    "Purchase order value and state by vendor and month",
    (
        "SELECT v.name AS vendor, substr(p.ordered_on, 1, 7) AS ordered_month, "
        "COUNT(*) AS orders, SUM(p.amount) AS amount_cents, "
        "SUM(p.status IN ('draft','approved')) AS open_orders, "
        "SUM(p.status IN ('received','invoiced')) AS fulfilled_orders, "
        "SUM(p.status = 'cancelled') AS cancelled_orders, "
        "SUM(p.status IN ('draft','approved') AND p.expected_on < :as_of) AS overdue_open, "
        "MIN(p.expected_on) AS earliest_expected_on "
        "FROM purchase_order p JOIN vendor v ON v.id = p.vendor "
        "GROUP BY v.name, ordered_month ORDER BY ordered_month, v.name"
    ),
    alert=("overdue_open", 0),
)

report(
    "site_opening_cohort",
    "facilities",
    "Sites and capacity by opening year",
    (
        "SELECT substr(opened_on, 1, 4) AS opened_year, COUNT(*) AS sites, "
        "SUM(capacity_seats) AS capacity_seats, SUM(status = 'active') AS active_sites, "
        "SUM(status = 'planned') AS planned_sites, SUM(status = 'closed') AS closed_sites, "
        "COUNT(DISTINCT country) AS countries, "
        "SUM(capacity_seats) * 100 / COUNT(*) AS avg_capacity_x100 "
        "FROM site GROUP BY opened_year ORDER BY opened_year"
    ),
    alert=("planned_sites", 2),
)

report(
    "purchase_order_expected_horizon",
    "facilities",
    "Open purchase orders by expected-delivery horizon",
    (
        "SELECT CASE WHEN expected_on < :as_of THEN 'overdue' "
        "WHEN expected_on <= date(:as_of, '+7 days') THEN 'due_7d' "
        "WHEN expected_on <= date(:as_of, '+30 days') THEN 'due_30d' ELSE 'later' END "
        "AS horizon, COUNT(*) AS orders, SUM(amount) AS amount_cents, "
        "SUM(status = 'draft') AS draft_orders, SUM(status = 'approved') AS approved_orders, "
        "COUNT(DISTINCT vendor) AS vendors, MIN(expected_on) AS earliest_expected_on, "
        "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM purchase_order "
        "WHERE status IN ('draft','approved')), 1) AS share_bp "
        "FROM purchase_order WHERE status IN ('draft','approved') "
        "GROUP BY horizon ORDER BY earliest_expected_on"
    ),
    alert=("draft_orders", 2),
)
