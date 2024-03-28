"""Report declarations: facilities."""

from callline.reports_engine import report

report(
    "sites_capacity",
    "facilities",
    "Site seat capacity",
    (
        "SELECT name, city, capacity_seats FROM site WHERE status = 'active' ORDER "
        "BY capacity_seats DESC "
    ),
)

report(
    "workstations_by_status",
    "facilities",
    "Workstations by status",
    ("SELECT status, COUNT(*) AS workstations FROM workstation GROUP BY status ORDER BY status "),
)

report(
    "headsets_by_status",
    "facilities",
    "Headsets by status",
    (
        "SELECT status, COUNT(*) AS headsets, SUM(cost) AS cost_cents FROM "
        "headset_asset GROUP BY status ORDER BY status "
    ),
)

report(
    "licence_spend",
    "facilities",
    "Software licence spend by product",
    (
        "SELECT product, seats, annual_cost AS annual_cost_cents, expires_on FROM "
        "software_license WHERE status IN ('active','expiring') ORDER BY "
        "annual_cost_cents DESC "
    ),
)

report(
    "licences_expiring",
    "facilities",
    "Licences expiring by a date",
    (
        "SELECT product, seats, expires_on FROM software_license WHERE status IN "
        "('active','expiring') AND expires_on <= :until ORDER BY expires_on "
    ),
)

report(
    "vendors_by_category",
    "facilities",
    "Vendors by category",
    (
        "SELECT category, COUNT(*) AS vendors FROM vendor WHERE status = 'active' "
        "GROUP BY category ORDER BY vendors DESC "
    ),
)

report(
    "purchase_orders_open",
    "facilities",
    "Open purchase orders by vendor",
    (
        "SELECT v.name AS vendor, COUNT(*) AS orders, SUM(p.amount) AS amount_cents "
        "FROM purchase_order p JOIN vendor v ON v.id = p.vendor WHERE p.status IN "
        "('approved','received') GROUP BY v.name ORDER BY amount_cents DESC "
    ),
    alert=("amount_cents", 0),
)

report(
    "workstation_occupancy",
    "facilities",
    "Workstation occupancy by site",
    (
        "SELECT s.name AS site, COUNT(w.id) AS workstations, SUM(CASE WHEN w.status "
        "= 'assigned' THEN 1 ELSE 0 END) AS assigned FROM site s LEFT JOIN "
        "workstation w ON w.site = s.id GROUP BY s.name ORDER BY workstations DESC "
    ),
)

report(
    "headsets_by_model",
    "facilities",
    "Headsets by model and status",
    (
        "SELECT model, status, COUNT(*) AS headsets, SUM(cost) AS cost_cents FROM "
        "headset_asset GROUP BY model, status ORDER BY headsets DESC "
    ),
)

report(
    "licence_seats",
    "facilities",
    "Software licence seats by product",
    (
        "SELECT product, SUM(seats) AS seats, SUM(annual_cost) AS cost_cents FROM "
        "software_license GROUP BY product ORDER BY cost_cents DESC "
    ),
)
