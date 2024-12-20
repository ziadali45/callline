"""clients audit reports: status ledgers, dimensions, numeric profiles, horizons."""

from callline.reports_engine import report

report(
    "client_status_ledger_audit",
    "clients",
    "client records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "client),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(credit_limit),0) AS "
        "total_credit_limit, COALESCE(MAX(credit_limit),0) AS max_credit_limit FROM client "
        "GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "client_by_name_audit",
    "clients",
    "client records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM client),1) AS share_bp, COALESCE(SUM(credit_limit),0) AS "
        "total_credit_limit, COALESCE(MAX(credit_limit),0) AS max_credit_limit FROM client "
        "GROUP BY name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "client_numeric_profile_audit",
    "clients",
    "client numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(credit_limit),0) AS "
        "total_credit_limit, COALESCE(SUM(credit_limit),0) * 10 / COUNT(*) AS "
        "avg_credit_limit_x10, MIN(credit_limit) AS min_credit_limit, MAX(credit_limit) AS "
        "max_credit_limit FROM client GROUP BY status ORDER BY status "
    ),
)

report(
    "contract_status_ledger_audit",
    "clients",
    "contract records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "contract),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(monthly_fee),0) AS "
        "total_monthly_fee, COALESCE(MAX(monthly_fee),0) AS max_monthly_fee, "
        "COALESCE(SUM(seat_commitment),0) AS total_seat_commitment, "
        "COALESCE(MAX(seat_commitment),0) AS max_seat_commitment, "
        "COALESCE(SUM(service_hours),0) AS total_service_hours, COALESCE(MAX(service_hours),0) "
        "AS max_service_hours FROM contract GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "contract_by_name_audit",
    "clients",
    "contract records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM contract),1) AS share_bp, COALESCE(SUM(monthly_fee),0) AS "
        "total_monthly_fee, COALESCE(MAX(monthly_fee),0) AS max_monthly_fee, "
        "COALESCE(SUM(seat_commitment),0) AS total_seat_commitment, "
        "COALESCE(MAX(seat_commitment),0) AS max_seat_commitment, "
        "COALESCE(SUM(service_hours),0) AS total_service_hours, COALESCE(MAX(service_hours),0) "
        "AS max_service_hours FROM contract GROUP BY name, status ORDER BY records DESC, name, "
        "status "
    ),
)

report(
    "contract_numeric_profile_audit",
    "clients",
    "contract numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(monthly_fee),0) AS total_monthly_fee, "
        "COALESCE(SUM(monthly_fee),0) * 10 / COUNT(*) AS avg_monthly_fee_x10, MIN(monthly_fee) "
        "AS min_monthly_fee, MAX(monthly_fee) AS max_monthly_fee, "
        "COALESCE(SUM(seat_commitment),0) AS total_seat_commitment, "
        "COALESCE(SUM(seat_commitment),0) * 10 / COUNT(*) AS avg_seat_commitment_x10, "
        "MIN(seat_commitment) AS min_seat_commitment, MAX(seat_commitment) AS "
        "max_seat_commitment, COALESCE(SUM(service_hours),0) AS total_service_hours, "
        "COALESCE(SUM(service_hours),0) * 10 / COUNT(*) AS avg_service_hours_x10, "
        "MIN(service_hours) AS min_service_hours, MAX(service_hours) AS max_service_hours FROM "
        "contract GROUP BY status ORDER BY status "
    ),
)

report(
    "contract_starts_on_horizon_audit",
    "clients",
    "contract starts on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(starts_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(starts_on) = date(:as_of)) AS on_as_of, SUM(date(starts_on) > "
        "date(:as_of) AND date(starts_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(starts_on) > date(:as_of, '+7 days')) AS later, MIN(date(starts_on)) AS "
        "earliest, MAX(date(starts_on)) AS latest FROM contract GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "contract_reference_audit",
    "clients",
    "contract reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS client_code, r0.status AS "
        "client_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM contract),1) AS share_bp "
        "FROM contract t LEFT JOIN client r0 ON r0.id = t.client GROUP BY t.status, r0.code, "
        "r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "rate_card_status_ledger_audit",
    "clients",
    "rate card records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "rate_card),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(per_minute),0) AS "
        "total_per_minute, COALESCE(MAX(per_minute),0) AS max_per_minute, "
        "COALESCE(SUM(per_ticket),0) AS total_per_ticket, COALESCE(MAX(per_ticket),0) AS "
        "max_per_ticket, COALESCE(SUM(after_hours_uplift),0) AS total_after_hours_uplift, "
        "COALESCE(MAX(after_hours_uplift),0) AS max_after_hours_uplift FROM rate_card GROUP BY "
        "status ORDER BY records DESC, status "
    ),
)

report(
    "rate_card_by_name_audit",
    "clients",
    "rate card records by name and status",
    (
        "SELECT name AS name, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM rate_card),1) AS share_bp, COALESCE(SUM(per_minute),0) AS "
        "total_per_minute, COALESCE(MAX(per_minute),0) AS max_per_minute, "
        "COALESCE(SUM(per_ticket),0) AS total_per_ticket, COALESCE(MAX(per_ticket),0) AS "
        "max_per_ticket, COALESCE(SUM(after_hours_uplift),0) AS total_after_hours_uplift, "
        "COALESCE(MAX(after_hours_uplift),0) AS max_after_hours_uplift FROM rate_card GROUP BY "
        "name, status ORDER BY records DESC, name, status "
    ),
)

report(
    "rate_card_numeric_profile_audit",
    "clients",
    "rate card numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(per_minute),0) AS total_per_minute, "
        "COALESCE(SUM(per_minute),0) * 10 / COUNT(*) AS avg_per_minute_x10, MIN(per_minute) AS "
        "min_per_minute, MAX(per_minute) AS max_per_minute, COALESCE(SUM(per_ticket),0) AS "
        "total_per_ticket, COALESCE(SUM(per_ticket),0) * 10 / COUNT(*) AS avg_per_ticket_x10, "
        "MIN(per_ticket) AS min_per_ticket, MAX(per_ticket) AS max_per_ticket, "
        "COALESCE(SUM(after_hours_uplift),0) AS total_after_hours_uplift, "
        "COALESCE(SUM(after_hours_uplift),0) * 10 / COUNT(*) AS avg_after_hours_uplift_x10, "
        "MIN(after_hours_uplift) AS min_after_hours_uplift, MAX(after_hours_uplift) AS "
        "max_after_hours_uplift FROM rate_card GROUP BY status ORDER BY status "
    ),
)

report(
    "rate_card_effective_from_horizon_audit",
    "clients",
    "rate card effective from horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(effective_from) < date(:as_of)) AS "
        "before_as_of, SUM(date(effective_from) = date(:as_of)) AS on_as_of, "
        "SUM(date(effective_from) > date(:as_of) AND date(effective_from) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(effective_from) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(effective_from)) AS earliest, MAX(date(effective_from)) AS latest FROM "
        "rate_card GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "rate_card_reference_audit",
    "clients",
    "rate card reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS contract_code, r0.status AS "
        "contract_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM rate_card),1) AS "
        "share_bp FROM rate_card t LEFT JOIN contract r0 ON r0.id = t.contract GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "client_invoice_status_ledger_audit",
    "clients",
    "client invoice records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "client_invoice),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(subtotal),0) AS "
        "total_subtotal, COALESCE(MAX(subtotal),0) AS max_subtotal, COALESCE(SUM(tax),0) AS "
        "total_tax, COALESCE(MAX(tax),0) AS max_tax, COALESCE(SUM(total),0) AS total_total, "
        "COALESCE(MAX(total),0) AS max_total FROM client_invoice GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "client_invoice_numeric_profile_audit",
    "clients",
    "client invoice numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(subtotal),0) AS total_subtotal, "
        "COALESCE(SUM(subtotal),0) * 10 / COUNT(*) AS avg_subtotal_x10, MIN(subtotal) AS "
        "min_subtotal, MAX(subtotal) AS max_subtotal, COALESCE(SUM(tax),0) AS total_tax, "
        "COALESCE(SUM(tax),0) * 10 / COUNT(*) AS avg_tax_x10, MIN(tax) AS min_tax, MAX(tax) AS "
        "max_tax, COALESCE(SUM(total),0) AS total_total, COALESCE(SUM(total),0) * 10 / COUNT(*) "
        "AS avg_total_x10, MIN(total) AS min_total, MAX(total) AS max_total FROM client_invoice "
        "GROUP BY status ORDER BY status "
    ),
)

report(
    "client_invoice_period_start_horizon_audit",
    "clients",
    "client invoice period start horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(period_start) < date(:as_of)) AS "
        "before_as_of, SUM(date(period_start) = date(:as_of)) AS on_as_of, "
        "SUM(date(period_start) > date(:as_of) AND date(period_start) <= date(:as_of, '+7 "
        "days')) AS within_week, SUM(date(period_start) > date(:as_of, '+7 days')) AS later, "
        "MIN(date(period_start)) AS earliest, MAX(date(period_start)) AS latest FROM "
        "client_invoice GROUP BY status ORDER BY status "
    ),
    alert=("before_as_of", 0),
)

report(
    "client_invoice_reference_audit",
    "clients",
    "client invoice reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS contract_code, r0.status AS "
        "contract_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM client_invoice),1) AS "
        "share_bp FROM client_invoice t LEFT JOIN contract r0 ON r0.id = t.contract GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "invoice_line_status_ledger_audit",
    "clients",
    "invoice line records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "invoice_line),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(quantity),0) AS "
        "total_quantity, COALESCE(MAX(quantity),0) AS max_quantity, COALESCE(SUM(unit_price),0) "
        "AS total_unit_price, COALESCE(MAX(unit_price),0) AS max_unit_price, "
        "COALESCE(SUM(amount),0) AS total_amount, COALESCE(MAX(amount),0) AS max_amount FROM "
        "invoice_line GROUP BY status ORDER BY records DESC, status "
    ),
)

report(
    "invoice_line_by_description_audit",
    "clients",
    "invoice line records by description and status",
    (
        "SELECT description AS description, status, COUNT(*) AS records, COUNT(*) * 10000 / "
        "MAX((SELECT COUNT(*) FROM invoice_line),1) AS share_bp, COALESCE(SUM(quantity),0) AS "
        "total_quantity, COALESCE(MAX(quantity),0) AS max_quantity, COALESCE(SUM(unit_price),0) "
        "AS total_unit_price, COALESCE(MAX(unit_price),0) AS max_unit_price, "
        "COALESCE(SUM(amount),0) AS total_amount, COALESCE(MAX(amount),0) AS max_amount FROM "
        "invoice_line GROUP BY description, status ORDER BY records DESC, description, status "
    ),
)

report(
    "invoice_line_numeric_profile_audit",
    "clients",
    "invoice line numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(quantity),0) AS total_quantity, "
        "COALESCE(SUM(quantity),0) * 10 / COUNT(*) AS avg_quantity_x10, MIN(quantity) AS "
        "min_quantity, MAX(quantity) AS max_quantity, COALESCE(SUM(unit_price),0) AS "
        "total_unit_price, COALESCE(SUM(unit_price),0) * 10 / COUNT(*) AS avg_unit_price_x10, "
        "MIN(unit_price) AS min_unit_price, MAX(unit_price) AS max_unit_price, "
        "COALESCE(SUM(amount),0) AS total_amount, COALESCE(SUM(amount),0) * 10 / COUNT(*) AS "
        "avg_amount_x10, MIN(amount) AS min_amount, MAX(amount) AS max_amount FROM invoice_line "
        "GROUP BY status ORDER BY status "
    ),
)

report(
    "invoice_line_reference_audit",
    "clients",
    "invoice line reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS invoice_code, r0.status AS "
        "invoice_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM invoice_line),1) AS "
        "share_bp FROM invoice_line t LEFT JOIN client_invoice r0 ON r0.id = t.invoice GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)

report(
    "credit_note_status_ledger_audit",
    "clients",
    "credit note records by status with share and span",
    (
        "SELECT status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM "
        "credit_note),1) AS share_bp, MIN(created_at) AS first_created, MAX(created_at) AS "
        "last_created, COUNT(DISTINCT code) AS codes, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM credit_note GROUP BY status ORDER BY "
        "records DESC, status "
    ),
)

report(
    "credit_note_by_reason_audit",
    "clients",
    "credit note records by reason and status",
    (
        "SELECT reason AS reason, status, COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT "
        "COUNT(*) FROM credit_note),1) AS share_bp, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(MAX(amount),0) AS max_amount FROM credit_note GROUP BY reason, status ORDER "
        "BY records DESC, reason, status "
    ),
)

report(
    "credit_note_numeric_profile_audit",
    "clients",
    "credit note numeric profile by status",
    (
        "SELECT status, COUNT(*) AS records, COALESCE(SUM(amount),0) AS total_amount, "
        "COALESCE(SUM(amount),0) * 10 / COUNT(*) AS avg_amount_x10, MIN(amount) AS min_amount, "
        "MAX(amount) AS max_amount FROM credit_note GROUP BY status ORDER BY status "
    ),
)

report(
    "credit_note_issued_on_horizon_audit",
    "clients",
    "credit note issued on horizon against as-of",
    (
        "SELECT status, COUNT(*) AS records, SUM(date(issued_on) < date(:as_of)) AS "
        "before_as_of, SUM(date(issued_on) = date(:as_of)) AS on_as_of, SUM(date(issued_on) > "
        "date(:as_of) AND date(issued_on) <= date(:as_of, '+7 days')) AS within_week, "
        "SUM(date(issued_on) > date(:as_of, '+7 days')) AS later, MIN(date(issued_on)) AS "
        "earliest, MAX(date(issued_on)) AS latest FROM credit_note GROUP BY status ORDER BY "
        "status "
    ),
    alert=("before_as_of", 0),
)

report(
    "credit_note_reference_audit",
    "clients",
    "credit note reference targets by status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, r0.code AS invoice_code, r0.status AS "
        "invoice_status, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM credit_note),1) AS "
        "share_bp FROM credit_note t LEFT JOIN client_invoice r0 ON r0.id = t.invoice GROUP BY "
        "t.status, r0.code, r0.status ORDER BY records DESC, t.status "
    ),
)
