"""Report declarations: facilities."""

from callline.reports_engine import report

report(
    "workstations_by_status",
    "facilities",
    "Workstations by status",
    ("SELECT status, COUNT(*) AS workstations FROM workstation GROUP BY status ORDER BY status "),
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

