"""facilities audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "site_status_ledger_audit",
    "facilities",
    "site records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "site),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(capacity_seats),0) AS "
        "total_capacity_seats, COALESCE(MAX(capacity_seats),0) AS max_capacity_seats FROM site "
        "GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "site_by_name_audit",
    "facilities",
    "site records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM site),1) AS share_bp, COALESCE(SUM(capacity_seats),0) AS "
        "total_capacity_seats, COALESCE(MAX(capacity_seats),0) AS max_capacity_seats FROM site "
        "GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "site_numeric_profile_audit",
    "facilities",
    "site numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(capacity_seats),0) AS "
        "total_capacity_seats, COALESCE(SUM(capacity_seats),0) * 10 / COUNT(*) AS "
        "avg_capacity_seats_x10, MIN(capacity_seats) AS min_capacity_seats, MAX(capacity_seats) "
        "AS max_capacity_seats FROM site GROUP BY status ORDER BY status "
    ),
)

report(
    "site_opened_on_horizon_audit",
    "facilities",
    "site opened on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(opened_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(opened_on) = date(:as_of)) AS on_as_of, SUM(date(opened_on) > "
        "date(:as_of) AND date(opened_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(opened_on) > date(:as_of, '+7 days')) AS later, MIN(date(opened_on)) AS "
        "earliest, MAX(date(opened_on)) AS latest FROM site GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "workstation_status_ledger_audit",
    "facilities",
    "workstation records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "workstation),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes FROM workstation GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "workstation_by_label_audit",
    "facilities",
    "workstation records by label and status",
    (
        "SELECT label AS label, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM workstation),1) AS share_bp FROM workstation GROUP BY label, status "
        "ORDER BY records DESC, label, status "
    ),
)

report(
    "workstation_reference_audit",
    "facilities",
    "workstation reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS site_code, r0.status AS "
        "site_status, r1.code AS agent_code, r1.status AS agent_status, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM workstation),1) AS share_bp FROM workstation t LEFT JOIN "
        "site r0 ON r0.id = t.site LEFT JOIN agent r1 ON r1.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status, r1.code, r1.status ORDER BY records DESC, t.status "
    ),
)

report(
    "headset_asset_status_ledger_audit",
    "facilities",
    "headset asset records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "headset_asset),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(cost),0) AS total_cost, "
        "COALESCE(MAX(cost),0) AS max_cost FROM headset_asset GROUP BY status ORDER BY records "
        "DESC, status "
    ),
)

report(
    "headset_asset_by_serial_audit",
    "facilities",
    "headset asset records by serial and status",
    (
        "SELECT serial AS serial, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM headset_asset),1) AS share_bp, COALESCE(SUM(cost),0) AS total_cost, "
        "COALESCE(MAX(cost),0) AS max_cost FROM headset_asset GROUP BY serial, status ORDER BY "
        "records DESC, serial, status "
    ),
)

report(
    "headset_asset_numeric_profile_audit",
    "facilities",
    "headset asset numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(cost),0) AS total_cost, "
        "COALESCE(SUM(cost),0) * 10 / COUNT(*) AS avg_cost_x10, MIN(cost) AS min_cost, "
        "MAX(cost) AS max_cost FROM headset_asset GROUP BY status ORDER BY status "
    ),
)

report(
    "headset_asset_purchased_on_horizon_audit",
    "facilities",
    "headset asset purchased on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(purchased_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(purchased_on) = date(:as_of)) AS on_as_of, "
        "SUM(date(purchased_on) > date(:as_of) AND date(purchased_on) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(purchased_on) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(purchased_on)) AS earliest, MAX(date(purchased_on)) AS latest FROM "
        "headset_asset GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "headset_asset_reference_audit",
    "facilities",
    "headset asset reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS agent_code, r0.status AS "
        "agent_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM headset_asset),1) AS "
        "share_bp FROM headset_asset t LEFT JOIN agent r0 ON r0.id = t.agent GROUP BY t.status, "
        "r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "software_license_status_ledger_audit",
    "facilities",
    "software license records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "software_license),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(seats),0) AS total_seats, "
        "COALESCE(MAX(seats),0) AS max_seats, COALESCE(SUM(annual_cost),0) AS "
        "total_annual_cost, COALESCE(MAX(annual_cost),0) AS max_annual_cost FROM "
        "software_license GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "software_license_by_product_audit",
    "facilities",
    "software license records by product and status",
    (
        "SELECT product AS product, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM software_license),1) AS share_bp, COALESCE(SUM(seats),0) AS total_seats, "
        "COALESCE(MAX(seats),0) AS max_seats, COALESCE(SUM(annual_cost),0) AS "
        "total_annual_cost, COALESCE(MAX(annual_cost),0) AS max_annual_cost FROM "
        "software_license GROUP BY product, status ORDER BY records DESC, product, status "
    ),
)

report(
    "software_license_numeric_profile_audit",
    "facilities",
    "software license numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(seats),0) AS total_seats, "
        "COALESCE(SUM(seats),0) * 10 / COUNT(*) AS avg_seats_x10, MIN(seats) AS min_seats, "
        "MAX(seats) AS max_seats, COALESCE(SUM(annual_cost),0) AS total_annual_cost, "
        "COALESCE(SUM(annual_cost),0) * 10 / COUNT(*) AS avg_annual_cost_x10, MIN(annual_cost) "
        "AS min_annual_cost, MAX(annual_cost) AS max_annual_cost FROM software_license GROUP BY "
        "status ORDER BY status "
    ),
)

report(
    "software_license_expires_on_horizon_audit",
    "facilities",
    "software license expires on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(expires_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(expires_on) = date(:as_of)) AS on_as_of, SUM(date(expires_on) > "
        "date(:as_of) AND date(expires_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(expires_on) > date(:as_of, '+7 days')) AS later, MIN(date(expires_on)) AS "
        "earliest, MAX(date(expires_on)) AS latest FROM software_license GROUP BY status ORDER "
        "BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "software_license_reference_audit",
    "facilities",
    "software license reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS vendor_code, r0.status AS "
        "vendor_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM software_license),1) AS "
        "share_bp FROM software_license t LEFT JOIN vendor r0 ON r0.id = t.vendor GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "vendor_status_ledger_audit",
    "facilities",
    "vendor records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "vendor),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(payment_terms_days),0) AS "
        "total_payment_terms_days, COALESCE(MAX(payment_terms_days),0) AS "
        "max_payment_terms_days FROM vendor GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "vendor_by_name_audit",
    "facilities",
    "vendor records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM vendor),1) AS share_bp, COALESCE(SUM(payment_terms_days),0) AS "
        "total_payment_terms_days, COALESCE(MAX(payment_terms_days),0) AS "
        "max_payment_terms_days FROM vendor GROUP BY name, status ORDER BY records DESC, name, "
        "status "
    ),
)

report(
    "vendor_numeric_profile_audit",
    "facilities",
    "vendor numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(payment_terms_days),0) AS "
        "total_payment_terms_days, COALESCE(SUM(payment_terms_days),0) * 10 / COUNT(*) AS "
        "avg_payment_terms_days_x10, MIN(payment_terms_days) AS min_payment_terms_days, "
        "MAX(payment_terms_days) AS max_payment_terms_days FROM vendor GROUP BY status ORDER BY "
        "status "
    ),
)

report(
    "purchase_order_status_ledger_audit",
    "facilities",
    "purchase order records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "purchase_order),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM purchase_order GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "purchase_order_by_description_audit",
    "facilities",
    "purchase order records by description and status",
    (
        "SELECT description AS description, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM purchase_order),1) AS share_bp, COALESCE(SUM(amount),0) AS "
        "total_amount, COALESCE(MAX(amount),0) AS max_amount FROM purchase_order GROUP BY "
        "description, status ORDER BY records DESC, description, status "
    ),
)

report(
    "purchase_order_numeric_profile_audit",
    "facilities",
    "purchase order numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(SUM(amount),0) * 10 / COUNT(*) AS avg_amount_x10, MIN(amount) AS min_amount, "
        "MAX(amount) AS max_amount FROM purchase_order GROUP BY status ORDER BY status "
    ),
)

report(
    "purchase_order_ordered_on_horizon_audit",
    "facilities",
    "purchase order ordered on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(ordered_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(ordered_on) = date(:as_of)) AS on_as_of, SUM(date(ordered_on) > "
        "date(:as_of) AND date(ordered_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(ordered_on) > date(:as_of, '+7 days')) AS later, MIN(date(ordered_on)) AS "
        "earliest, MAX(date(ordered_on)) AS latest FROM purchase_order GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "purchase_order_reference_audit",
    "facilities",
    "purchase order reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS vendor_code, r0.status AS "
        "vendor_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM purchase_order),1) AS "
        "share_bp FROM purchase_order t LEFT JOIN vendor r0 ON r0.id = t.vendor GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)
