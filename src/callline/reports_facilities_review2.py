"""Facilities second review reports: floor, model, and vendor views.

Licence seat cost divides annual cost by seats in integer cents;
purchase totals group by vendor without joining licences.
"""

from callline.reports_engine import report

report(
    "workstation_floor_mix_review",
    "facilities",
    "Workstations by site and floor",
    (
        "SELECT s.code AS site, w.floor AS floor, COUNT(*) AS workstations, "
        "SUM(w.status = 'assigned') AS assigned, SUM(w.status = 'maintenance') AS "
        "maintenance FROM workstation w JOIN site s ON s.id = w.site GROUP BY s.id, "
        "w.floor ORDER BY s.code, w.floor"
    ),
)

report(
    "headset_model_cost_review",
    "facilities",
    "Headset cost by model",
    (
        "SELECT model, COUNT(*) AS headsets, SUM(cost) AS total_cost, SUM(cost) / "
        "COUNT(*) AS avg_cost, SUM(status = 'issued') AS issued, SUM(status = "
        "'repair') AS repair FROM headset_asset GROUP BY model ORDER BY total_cost "
        "DESC, model"
    ),
)

report(
    "licence_seat_cost_review",
    "facilities",
    "Licence cost per seat",
    (
        "SELECT code, product, status, seats, annual_cost, annual_cost / MAX(seats, "
        "1) AS cost_per_seat, expires_on FROM software_license ORDER BY cost_per_seat "
        "DESC, code"
    ),
)

report(
    "vendor_terms_review",
    "facilities",
    "Vendors by payment terms",
    (
        "SELECT payment_terms_days, COUNT(*) AS vendors, SUM(status = 'active') AS "
        "active, COUNT(DISTINCT category) AS categories FROM vendor GROUP BY "
        "payment_terms_days ORDER BY payment_terms_days"
    ),
)

report(
    "purchase_vendor_pipeline_review",
    "facilities",
    "Purchase orders per vendor",
    (
        "SELECT v.code AS vendor, COUNT(p.id) AS orders, SUM(p.amount) AS amount, "
        "SUM(p.status = 'approved') AS approved, SUM(p.status = 'invoiced') AS "
        "invoiced, MAX(p.expected_on) AS latest_expected FROM vendor v JOIN "
        "purchase_order p ON p.vendor = v.id GROUP BY v.id ORDER BY amount DESC, "
        "v.code"
    ),
)

report(
    "site_capacity_country_review",
    "facilities",
    "Site capacity by country",
    (
        "SELECT country, COUNT(*) AS sites, SUM(status = 'active') AS active_sites, "
        "SUM(capacity_seats) AS capacity_seats, MIN(opened_on) AS first_opened FROM "
        "site GROUP BY country ORDER BY capacity_seats DESC, country"
    ),
)
