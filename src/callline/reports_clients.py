"""Report declarations: clients."""

from callline.reports_engine import report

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

