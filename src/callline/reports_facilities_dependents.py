"""facilities dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "site_dependents_audit",
    "facilities",
    "site dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "agent_records, COALESCE(SUM(c0.status NOT IN ('exited')),0) AS agent_open, "
        "COUNT(DISTINCT c1.id) AS holiday_records, COALESCE(SUM(c1.status NOT IN "
        "('observed')),0) AS holiday_open, COUNT(DISTINCT c2.id) AS trunk_records, "
        "COALESCE(SUM(c2.status NOT IN ('decommissioned')),0) AS trunk_open, "
        "COALESCE(SUM(c2.channels),0) AS trunk_channels_total, COUNT(DISTINCT c3.id) AS "
        "extension_records, COALESCE(SUM(c3.status NOT IN ('disabled')),0) AS extension_open, "
        "COUNT(DISTINCT c4.id) AS workstation_records, COALESCE(SUM(c4.status NOT IN "
        "('retired')),0) AS workstation_open FROM site t LEFT JOIN agent c0 ON c0.site = t.id "
        "LEFT JOIN holiday c1 ON c1.site = t.id LEFT JOIN trunk c2 ON c2.site = t.id LEFT JOIN "
        "extension c3 ON c3.site = t.id LEFT JOIN workstation c4 ON c4.site = t.id GROUP BY "
        "t.status ORDER BY t.status "
    ),
)

report(
    "workstation_parent_context_audit",
    "facilities",
    "workstation records in site context",
    (
        "SELECT p.code AS site_code, p.status AS site_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM workstation),1) AS share_bp FROM "
        "workstation t LEFT JOIN site p ON p.id = t.site GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "headset_asset_parent_context_audit",
    "facilities",
    "headset asset records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM headset_asset),1) AS share_bp, "
        "COALESCE(SUM(t.cost),0) AS total_cost, COALESCE(MAX(t.cost),0) AS max_cost FROM "
        "headset_asset t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "software_license_parent_context_audit",
    "facilities",
    "software license records in vendor context",
    (
        "SELECT p.code AS vendor_code, p.status AS vendor_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM software_license),1) AS "
        "share_bp, COALESCE(SUM(t.seats),0) AS total_seats, COALESCE(MAX(t.seats),0) AS "
        "max_seats, COALESCE(SUM(t.annual_cost),0) AS total_annual_cost, "
        "COALESCE(MAX(t.annual_cost),0) AS max_annual_cost FROM software_license t LEFT JOIN "
        "vendor p ON p.id = t.vendor GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "vendor_dependents_audit",
    "facilities",
    "vendor dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "software_license_records, COALESCE(SUM(c0.status NOT IN ('cancelled')),0) AS "
        "software_license_open, COALESCE(SUM(c0.seats),0) AS software_license_seats_total, "
        "COUNT(DISTINCT c1.id) AS purchase_order_records, COALESCE(SUM(c1.status NOT IN "
        "('cancelled')),0) AS purchase_order_open, COALESCE(SUM(c1.amount),0) AS "
        "purchase_order_amount_total FROM vendor t LEFT JOIN software_license c0 ON c0.vendor = "
        "t.id LEFT JOIN purchase_order c1 ON c1.vendor = t.id GROUP BY t.status ORDER BY "
        "t.status "
    ),
)

report(
    "purchase_order_parent_context_audit",
    "facilities",
    "purchase order records in vendor context",
    (
        "SELECT p.code AS vendor_code, p.status AS vendor_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM purchase_order),1) AS "
        "share_bp, COALESCE(SUM(t.amount),0) AS total_amount, COALESCE(MAX(t.amount),0) AS "
        "max_amount FROM purchase_order t LEFT JOIN vendor p ON p.id = t.vendor GROUP BY "
        "p.code, p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)
