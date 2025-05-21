"""facilities dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "site_dependents_audit",
    "facilities",
    "site dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM agent WHERE site "
        "= t.id) AS agent_records, (SELECT COUNT(*) FROM agent WHERE site = t.id AND status NOT "
        "IN ('exited')) AS agent_open, (SELECT COUNT(*) FROM holiday WHERE site = t.id) AS "
        "holiday_records, (SELECT COUNT(*) FROM holiday WHERE site = t.id AND status NOT IN "
        "('observed')) AS holiday_open, (SELECT COUNT(*) FROM trunk WHERE site = t.id) AS "
        "trunk_records, (SELECT COUNT(*) FROM trunk WHERE site = t.id AND status NOT IN "
        "('decommissioned')) AS trunk_open, (SELECT COALESCE(SUM(channels),0) FROM trunk WHERE "
        "site = t.id) AS trunk_channels_total, (SELECT COUNT(*) FROM extension WHERE site = "
        "t.id) AS extension_records, (SELECT COUNT(*) FROM extension WHERE site = t.id AND "
        "status NOT IN ('disabled')) AS extension_open, (SELECT COUNT(*) FROM workstation WHERE "
        "site = t.id) AS workstation_records, (SELECT COUNT(*) FROM workstation WHERE site = "
        "t.id AND status NOT IN ('retired')) AS workstation_open FROM site t GROUP BY t.status "
        "ORDER BY t.status "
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
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM software_license "
        "WHERE vendor = t.id) AS software_license_records, (SELECT COUNT(*) FROM "
        "software_license WHERE vendor = t.id AND status NOT IN ('cancelled')) AS "
        "software_license_open, (SELECT COALESCE(SUM(seats),0) FROM software_license WHERE "
        "vendor = t.id) AS software_license_seats_total, (SELECT COUNT(*) FROM purchase_order "
        "WHERE vendor = t.id) AS purchase_order_records, (SELECT COUNT(*) FROM purchase_order "
        "WHERE vendor = t.id AND status NOT IN ('cancelled')) AS purchase_order_open, (SELECT "
        "COALESCE(SUM(amount),0) FROM purchase_order WHERE vendor = t.id) AS "
        "purchase_order_amount_total FROM vendor t GROUP BY t.status ORDER BY t.status "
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
