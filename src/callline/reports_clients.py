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

