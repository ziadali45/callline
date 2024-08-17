"""Estate-supply reports: licences, vendors, and purchase orders.

Live licences are active or expiring ones; expired and cancelled rows
are counted apart. Money stays in integer cents, ratios are integer
basis points (multiplication before division), and day counts come
from ``unixepoch`` differences against caller-supplied ``:as_of``.
"""

from callline.reports_engine import report

report(
    "licence_expiry_risk",
    "facilities",
    "Live licences by days to expiry",
    (
        "SELECT l.product AS product, COALESCE(v.name, 'unassigned') AS vendor, l.status AS "
        "status, l.seats AS seats, l.annual_cost AS annual_cost_cents, l.annual_cost / "
        "MAX(l.seats, 1) AS cost_per_seat_cents, l.expires_on AS expires_on, "
        "(unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 AS days_to_expiry, "
        "MAX((unixepoch(:as_of) - unixepoch(l.expires_on)) / 86400, 0) AS overdue_days, CASE "
        "WHEN (unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 < 0 THEN 'past_expiry' "
        "WHEN (unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 <= 30 THEN 'within_30' "
        "WHEN (unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 <= 90 THEN 'within_90' "
        "ELSE 'later' END AS expiry_state FROM software_license l LEFT JOIN vendor v ON v.id "
        "= l.vendor WHERE l.status IN ('active', 'expiring') ORDER BY days_to_expiry, product"
    ),
    alert=("overdue_days", 0),
)

report(
    "licence_vendor_concentration",
    "facilities",
    "Live licence spend concentration by vendor",
    (
        "SELECT COALESCE(v.name, 'unassigned') AS vendor, COUNT(*) AS licences, "
        "SUM(l.status = 'active') AS active, SUM(l.status = 'expiring') AS expiring, "
        "SUM(l.status = 'expired') AS expired, SUM(l.status = 'cancelled') AS cancelled, "
        "SUM(CASE WHEN l.status IN ('active', 'expiring') THEN l.seats ELSE 0 END) AS "
        "live_seats, SUM(CASE WHEN l.status IN ('active', 'expiring') THEN l.annual_cost "
        "ELSE 0 END) AS live_cost_cents, SUM(CASE WHEN l.status IN ('active', 'expiring') "
        "THEN l.annual_cost ELSE 0 END) * 10000 / MAX((SELECT SUM(annual_cost) FROM "
        "software_license WHERE status IN ('active', 'expiring')), 1) AS share_bp, "
        "SUM(CASE WHEN l.status IN ('active', 'expiring') THEN l.annual_cost ELSE 0 END) / "
        "MAX(SUM(CASE WHEN l.status IN ('active', 'expiring') THEN l.seats ELSE 0 END), 1) "
        "AS avg_live_cost_per_seat_cents FROM software_license l LEFT JOIN vendor v ON v.id "
        "= l.vendor GROUP BY v.id, v.name ORDER BY share_bp DESC, vendor"
    ),
    alert=("share_bp", 5000),
)

report(
    "licence_seat_economics",
    "facilities",
    "Licence cost per seat by product",
    (
        "SELECT product, COUNT(*) AS licences, SUM(status IN ('active', 'expiring')) AS "
        "live_licences, SUM(seats) AS seats, SUM(CASE WHEN status IN ('active', 'expiring') "
        "THEN seats ELSE 0 END) AS live_seats, SUM(annual_cost) AS total_cost_cents, "
        "SUM(CASE WHEN status IN ('active', 'expiring') THEN annual_cost ELSE 0 END) AS "
        "live_cost_cents, SUM(CASE WHEN status IN ('active', 'expiring') THEN annual_cost "
        "ELSE 0 END) / MAX(SUM(CASE WHEN status IN ('active', 'expiring') THEN seats ELSE 0 "
        "END), 1) AS weighted_cost_per_seat_cents, COALESCE(MIN(CASE WHEN status IN "
        "('active', 'expiring') THEN annual_cost / MAX(seats, 1) END), 0) AS "
        "cheapest_live_per_seat_cents, COALESCE(MAX(CASE WHEN status IN ('active', "
        "'expiring') THEN annual_cost / MAX(seats, 1) END), 0) AS "
        "priciest_live_per_seat_cents, SUM(CASE WHEN status = 'expiring' THEN seats ELSE 0 "
        "END) AS expiring_seats FROM software_license GROUP BY product ORDER BY "
        "weighted_cost_per_seat_cents DESC, product"
    ),
    alert=("weighted_cost_per_seat_cents", 20000),
)

report(
    "vendor_terms_by_category",
    "facilities",
    "Vendor payment terms by category",
    (
        "SELECT category, COUNT(*) AS vendors, SUM(status = 'active') AS active, "
        "SUM(status = 'suspended') AS suspended, SUM(status = 'prospect') AS prospect, "
        "SUM(status = 'terminated') AS terminated, SUM(payment_terms_days) * 10 / COUNT(*) AS "
        "avg_terms_days_x10, MAX(payment_terms_days) AS max_terms_days, "
        "MIN(payment_terms_days) AS min_terms_days, SUM(status = 'active') * 10000 / "
        "COUNT(*) AS active_bp FROM vendor GROUP BY category ORDER BY vendors DESC, category"
    ),
    alert=("suspended", 0),
)

report(
    "vendor_spend_exposure",
    "facilities",
    "Open order and live licence exposure by vendor",
    (
        "WITH po AS (SELECT vendor, COUNT(*) AS orders, SUM(status IN ('approved', "
        "'received')) AS open_orders, SUM(CASE WHEN status IN ('approved', 'received') THEN "
        "amount ELSE 0 END) AS open_amount, SUM(CASE WHEN status = 'invoiced' THEN amount "
        "ELSE 0 END) AS invoiced_amount, SUM(CASE WHEN status = 'cancelled' THEN amount ELSE "
        "0 END) AS cancelled_amount, SUM(amount) AS total_amount FROM purchase_order GROUP "
        "BY vendor), lic AS (SELECT vendor, SUM(annual_cost) AS live_cost FROM "
        "software_license WHERE status IN ('active', 'expiring') AND vendor IS NOT NULL "
        "GROUP BY vendor) SELECT v.name AS vendor, v.category AS category, v.status AS "
        "status, COALESCE(po.orders, 0) AS orders, COALESCE(po.open_orders, 0) AS "
        "open_orders, COALESCE(po.open_amount, 0) AS open_amount_cents, "
        "COALESCE(po.invoiced_amount, 0) AS invoiced_amount_cents, "
        "COALESCE(po.cancelled_amount, 0) AS cancelled_amount_cents, "
        "COALESCE(po.total_amount, 0) AS total_amount_cents, COALESCE(po.open_amount, 0) * "
        "10000 / MAX(COALESCE(po.total_amount, 0), 1) AS open_share_bp, "
        "COALESCE(lic.live_cost, 0) AS live_licence_cost_cents, COALESCE(po.open_amount, 0) "
        "+ COALESCE(lic.live_cost, 0) AS combined_exposure_cents FROM vendor v LEFT JOIN po "
        "ON po.vendor = v.id LEFT JOIN lic ON lic.vendor = v.id ORDER BY "
        "combined_exposure_cents DESC, vendor"
    ),
    alert=("open_amount_cents", 500000),
)
