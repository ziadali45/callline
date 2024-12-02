"""Report declarations: facilities."""

from callline.reports_engine import report

report(
    "workstations_by_status",
    "facilities",
    "Workstations by status",
    ("SELECT status, COUNT(*) AS workstations FROM workstation GROUP BY status ORDER BY status "),
)
