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

report(
    "purchase_order_ageing_bands",
    "facilities",
    "Open purchase orders by age since ordering",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-7', -100000, 7), ('8-30', 8, 30), "
        "('31-60', 31, 60), ('61+', 61, 100000)) SELECT b.band AS band, COUNT(p.id) AS "
        "orders, COALESCE(SUM(p.amount), 0) AS amount_cents, COALESCE(SUM(p.expected_on < "
        ":as_of), 0) AS overdue_expected, COALESCE(SUM(p.status = 'draft'), 0) AS draft, "
        "COALESCE(SUM(p.status = 'approved'), 0) AS approved, COALESCE(SUM(p.status = "
        "'received'), 0) AS received, COUNT(p.id) * 10000 / MAX((SELECT COUNT(*) FROM "
        "purchase_order WHERE status IN ('draft', 'approved', 'received')), 1) AS share_bp "
        "FROM bands b LEFT JOIN purchase_order p ON p.status IN ('draft', 'approved', "
        "'received') AND (unixepoch(:as_of) - unixepoch(p.ordered_on)) / 86400 BETWEEN b.lo "
        "AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("overdue_expected", 0),
)

report(
    "purchase_order_delivery_risk",
    "facilities",
    "Approved and received orders against expected delivery",
    (
        "SELECT p.code AS code, v.name AS vendor, p.description AS description, p.status AS "
        "status, p.amount AS amount_cents, p.ordered_on AS ordered_on, p.expected_on AS "
        "expected_on, (unixepoch(p.expected_on) - unixepoch(p.ordered_on)) / 86400 AS "
        "lead_days, (unixepoch(p.expected_on) - unixepoch(:as_of)) / 86400 AS "
        "days_to_expected, MAX((unixepoch(:as_of) - unixepoch(p.expected_on)) / 86400, 0) AS "
        "overdue_days, CASE WHEN p.expected_on < :as_of THEN 'overdue' WHEN "
        "(unixepoch(p.expected_on) - unixepoch(:as_of)) / 86400 <= 7 THEN 'due_within_7' "
        "ELSE 'on_track' END AS delivery_state FROM purchase_order p JOIN vendor v ON v.id = "
        "p.vendor WHERE p.status IN ('approved', 'received') ORDER BY overdue_days DESC, "
        "expected_on, code"
    ),
    alert=("overdue_days", 0),
)

report(
    "purchase_order_cycle_by_vendor",
    "facilities",
    "Purchase order cycle outcomes by vendor",
    (
        "SELECT v.name AS vendor, COUNT(*) AS orders, SUM(p.status = 'draft') AS draft, "
        "SUM(p.status = 'approved') AS approved, SUM(p.status = 'received') AS received, "
        "SUM(p.status = 'invoiced') AS invoiced, SUM(p.status = 'cancelled') AS cancelled, "
        "SUM((unixepoch(p.expected_on) - unixepoch(p.ordered_on)) / 86400) * 10 / COUNT(*) "
        "AS avg_lead_days_x10, SUM(p.status IN ('received', 'invoiced')) * 10000 / "
        "MAX(COUNT(*) - SUM(p.status = 'cancelled'), 1) AS fulfil_bp, SUM(p.status = "
        "'cancelled') * 10000 / COUNT(*) AS cancelled_bp, SUM(p.amount) AS total_amount_cents "
        "FROM purchase_order p JOIN vendor v ON v.id = p.vendor GROUP BY v.id, v.name ORDER "
        "BY cancelled_bp DESC, orders DESC, vendor"
    ),
    alert=("cancelled_bp", 2500),
)

report(
    "vendor_licence_renewal_load",
    "facilities",
    "Live licence renewal load by vendor",
    (
        "SELECT COALESCE(v.name, 'unassigned') AS vendor, COUNT(*) AS live_licences, "
        "SUM(l.expires_on < :as_of) AS past_due, SUM((unixepoch(l.expires_on) - "
        "unixepoch(:as_of)) / 86400 BETWEEN 0 AND 30) AS due_within_30, "
        "SUM((unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 BETWEEN 31 AND 90) AS "
        "due_31_to_90, SUM(CASE WHEN (unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 "
        "<= 90 THEN l.seats ELSE 0 END) AS seats_at_risk, SUM(CASE WHEN "
        "(unixepoch(l.expires_on) - unixepoch(:as_of)) / 86400 <= 90 THEN l.annual_cost ELSE "
        "0 END) AS cost_at_risk_cents, MIN(l.expires_on) AS earliest_expiry, "
        "COALESCE(MAX(CASE WHEN l.expires_on < :as_of THEN (unixepoch(:as_of) - "
        "unixepoch(l.expires_on)) / 86400 END), 0) AS max_days_overdue FROM software_license "
        "l LEFT JOIN vendor v ON v.id = l.vendor WHERE l.status IN ('active', 'expiring') "
        "GROUP BY v.id, v.name ORDER BY cost_at_risk_cents DESC, vendor"
    ),
    alert=("past_due", 0),
)
