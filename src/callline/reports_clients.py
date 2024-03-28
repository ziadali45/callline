"""Report declarations: clients."""

from callline.reports_engine import report

report(
    "clients_by_status",
    "clients",
    "Clients by status",
    (
        "SELECT status, COUNT(*) AS clients, SUM(credit_limit) AS "
        "credit_limit_cents FROM client GROUP BY status ORDER BY status "
    ),
)

report(
    "contract_value",
    "clients",
    "Active contract value by client",
    (
        "SELECT c.name AS client, COUNT(*) AS contracts, SUM(k.monthly_fee) AS "
        "monthly_fee_cents, SUM(k.seat_commitment) AS seats FROM contract k JOIN "
        "client c ON c.id = k.client WHERE k.status IN ('active','expiring') GROUP "
        "BY c.name ORDER BY monthly_fee_cents DESC "
    ),
)

report(
    "invoices_outstanding",
    "clients",
    "Outstanding invoices by status",
    (
        "SELECT status, COUNT(*) AS invoices, SUM(total) AS total_cents FROM "
        "client_invoice WHERE status IN ('issued','overdue') GROUP BY status ORDER "
        "BY status "
    ),
    alert=("total_cents", 1000000),
)

report(
    "overdue_invoices",
    "clients",
    "Overdue invoices",
    (
        "SELECT i.code, c.name AS client, i.total AS total_cents, i.due_on FROM "
        "client_invoice i JOIN contract k ON k.id = i.contract JOIN client c ON "
        "c.id = k.client WHERE i.status = 'overdue' ORDER BY i.due_on "
    ),
    alert=("total_cents", 0),
)

report(
    "credit_notes_by_status",
    "clients",
    "Credit notes by status",
    (
        "SELECT status, COUNT(*) AS notes, SUM(amount) AS amount_cents FROM "
        "credit_note GROUP BY status ORDER BY status "
    ),
)

report(
    "rate_card_uplift",
    "clients",
    "After-hours uplift by contract",
    (
        "SELECT k.name AS contract, r.per_minute AS per_minute_cents, "
        "r.after_hours_uplift FROM rate_card r JOIN contract k ON k.id = r.contract "
        "WHERE r.status = 'active' ORDER BY r.after_hours_uplift DESC "
    ),
)

report(
    "client_credit_headroom",
    "clients",
    "Client credit headroom",
    (
        "SELECT c.name AS client, c.credit_limit AS limit_cents, "
        "COALESCE(SUM(i.total),0) AS outstanding_cents, c.credit_limit - "
        "COALESCE(SUM(i.total),0) AS headroom_cents FROM client c LEFT JOIN "
        "contract k ON k.client = c.id LEFT JOIN client_invoice i ON i.contract = "
        "k.id AND i.status IN ('issued','overdue') GROUP BY c.name, c.credit_limit "
        "ORDER BY headroom_cents "
    ),
    alert=("outstanding_cents", 0),
)

report(
    "contracts_expiring",
    "clients",
    "Contracts ending within a window",
    (
        "SELECT k.code, c.name AS client, k.ends_on, k.monthly_fee AS "
        "monthly_fee_cents FROM contract k JOIN client c ON c.id = k.client WHERE "
        "k.status IN ('active','expiring') AND k.ends_on <= :until ORDER BY "
        "k.ends_on "
    ),
)

report(
    "invoice_ageing",
    "clients",
    "Outstanding invoices by age band",
    (
        "SELECT CASE WHEN julianday(:as_of) - julianday(due_on) <= 0 THEN 'current' "
        "WHEN julianday(:as_of) - julianday(due_on) <= 30 THEN '1-30' WHEN "
        "julianday(:as_of) - julianday(due_on) <= 60 THEN '31-60' WHEN "
        "julianday(:as_of) - julianday(due_on) <= 90 THEN '61-90' ELSE '90+' END AS "
        "band, COUNT(*) AS invoices, SUM(total) AS total_cents FROM client_invoice "
        "WHERE status IN ('issued','overdue') GROUP BY band ORDER BY band "
    ),
    alert=("invoices", 10),
)

report(
    "credit_applied_by_client",
    "clients",
    "Applied credit notes by client",
    (
        "SELECT c.name AS client, COUNT(*) AS notes, SUM(n.amount) AS amount_cents "
        "FROM credit_note n JOIN client_invoice i ON i.id = n.invoice JOIN contract "
        "k ON k.id = i.contract JOIN client c ON c.id = k.client WHERE n.status = "
        "'applied' GROUP BY c.name ORDER BY amount_cents DESC "
    ),
)
