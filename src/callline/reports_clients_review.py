"""Clients review reports: exposure, reconciliation, and ageing.

Money stays integer cents; ratios are basis points with multiplication
before division. Reconciliation uses correlated subqueries per child so
invoice, line, and credit totals can never fan out against each other.
"""

from callline.reports_engine import report

report(
    "client_contract_exposure_review",
    "clients",
    "Live contract fees against each client credit limit",
    (
        "SELECT c.code AS client, c.name AS name, c.status AS status, "
        "COALESCE(SUM(k.status IN ('active','expiring')), 0) AS live_contracts, "
        "COALESCE(SUM(CASE WHEN k.status IN ('active','expiring') THEN "
        "k.seat_commitment ELSE 0 END), 0) AS seats, COALESCE(SUM(CASE WHEN k.status "
        "IN ('active','expiring') THEN k.monthly_fee ELSE 0 END), 0) AS monthly_fees, "
        "c.credit_limit AS credit_limit, CASE WHEN c.credit_limit > 0 THEN "
        "COALESCE(SUM(CASE WHEN k.status IN ('active','expiring') THEN k.monthly_fee "
        "ELSE 0 END), 0) * 10000 / c.credit_limit ELSE 0 END AS exposure_bp FROM "
        "client c LEFT JOIN contract k ON k.client = c.id GROUP BY c.id ORDER BY "
        "exposure_bp DESC, c.code"
    ),
    alert=("exposure_bp", 8000),
)

report(
    "contract_invoice_reconciliation_review",
    "clients",
    "Invoiced totals reconciled to lines and applied credits per contract",
    (
        "SELECT k.code AS contract, c.code AS client, k.status AS status, (SELECT "
        "COUNT(*) FROM client_invoice i WHERE i.contract = k.id AND i.status <> "
        "'void') AS invoices, (SELECT COALESCE(SUM(i.total), 0) FROM client_invoice i "
        "WHERE i.contract = k.id AND i.status <> 'void') AS invoiced_total, (SELECT "
        "COALESCE(SUM(l.amount), 0) FROM invoice_line l JOIN client_invoice i ON i.id "
        "= l.invoice WHERE i.contract = k.id AND i.status <> 'void' AND l.status = "
        "'open') AS lines_total, (SELECT COALESCE(SUM(n.amount), 0) FROM credit_note "
        "n JOIN client_invoice i ON i.id = n.invoice WHERE i.contract = k.id AND "
        "n.status = 'applied') AS credits_applied, (SELECT COALESCE(SUM(i.total), 0) "
        "FROM client_invoice i WHERE i.contract = k.id AND i.status <> 'void') - "
        "(SELECT COALESCE(SUM(l.amount), 0) FROM invoice_line l JOIN client_invoice i "
        "ON i.id = l.invoice WHERE i.contract = k.id AND i.status <> 'void' AND "
        "l.status = 'open') - (SELECT COALESCE(SUM(n.amount), 0) FROM credit_note n "
        "JOIN client_invoice i ON i.id = n.invoice WHERE i.contract = k.id AND "
        "n.status = 'applied') AS variance FROM contract k JOIN client c ON c.id = "
        "k.client ORDER BY k.code"
    ),
    alert=("variance", 0),
)

report(
    "invoice_due_bucket_review",
    "clients",
    "Open invoice value by days past due at the as-of date",
    (
        "SELECT CASE WHEN due_on >= :as_of THEN 'current' WHEN (unixepoch(:as_of) - "
        "unixepoch(due_on)) / 86400 <= 30 THEN '1-30' WHEN (unixepoch(:as_of) - "
        "unixepoch(due_on)) / 86400 <= 60 THEN '31-60' WHEN (unixepoch(:as_of) - "
        "unixepoch(due_on)) / 86400 <= 90 THEN '61-90' ELSE '90+' END AS bucket, "
        "COUNT(*) AS invoices, SUM(total) AS total, SUM(tax) AS tax, MIN(due_on) AS "
        "earliest_due, MAX(due_on) AS latest_due FROM client_invoice WHERE status IN "
        "('issued','overdue') GROUP BY bucket ORDER BY earliest_due"
    ),
)

report(
    "client_industry_concentration_review",
    "clients",
    "Client and live-fee concentration by industry",
    (
        "SELECT c.industry AS industry, COUNT(DISTINCT c.id) AS clients, "
        "COUNT(DISTINCT CASE WHEN c.status = 'active' THEN c.id END) AS "
        "active_clients, SUM(k.status IN ('active','expiring')) AS live_contracts, "
        "COALESCE(SUM(CASE WHEN k.status IN ('active','expiring') THEN k.monthly_fee "
        "ELSE 0 END), 0) AS monthly_fees, SUM(DISTINCT c.credit_limit) AS "
        "credit_limits FROM client c LEFT JOIN contract k ON k.client = c.id GROUP BY "
        "c.industry ORDER BY monthly_fees DESC, c.industry"
    ),
)

report(
    "contract_expiry_horizon_review",
    "clients",
    "Live contracts by days to expiry at the as-of date",
    (
        "SELECT CASE WHEN ends_on < :as_of THEN 'expired' WHEN (unixepoch(ends_on) - "
        "unixepoch(:as_of)) / 86400 <= 30 THEN '0-30' WHEN (unixepoch(ends_on) - "
        "unixepoch(:as_of)) / 86400 <= 90 THEN '31-90' WHEN (unixepoch(ends_on) - "
        "unixepoch(:as_of)) / 86400 <= 180 THEN '91-180' ELSE '180+' END AS horizon, "
        "COUNT(*) AS contracts, SUM(seat_commitment) AS seats, SUM(monthly_fee) AS "
        "monthly_fees, MIN(ends_on) AS earliest_end FROM contract WHERE status IN "
        "('active','expiring') GROUP BY horizon ORDER BY earliest_end"
    ),
)

report(
    "rate_card_spread_review",
    "clients",
    "Rate-card price spread per contract",
    (
        "SELECT k.code AS contract, COUNT(r.id) AS cards, SUM(r.status = 'active') AS "
        "active_cards, MIN(r.per_minute) AS min_per_minute, MAX(r.per_minute) AS "
        "max_per_minute, MIN(r.per_ticket) AS min_per_ticket, MAX(r.per_ticket) AS "
        "max_per_ticket, MAX(r.after_hours_uplift) AS max_uplift FROM contract k JOIN "
        "rate_card r ON r.contract = k.id GROUP BY k.id ORDER BY k.code"
    ),
)

report(
    "credit_note_reason_review",
    "clients",
    "Credit notes by reason and status",
    (
        "SELECT reason, status, COUNT(*) AS notes, SUM(amount) AS amount, "
        "MIN(issued_on) AS first_issued, MAX(issued_on) AS last_issued FROM "
        "credit_note GROUP BY reason, status ORDER BY reason, status"
    ),
)

report(
    "account_manager_exposure_review",
    "clients",
    "Account-manager portfolios with overdue invoice exposure",
    (
        "SELECT c.account_manager AS manager, COUNT(DISTINCT c.id) AS clients, "
        "COUNT(DISTINCT CASE WHEN c.status = 'active' THEN c.id END) AS "
        "active_clients, (SELECT COUNT(*) FROM contract k JOIN client c2 ON c2.id = "
        "k.client WHERE c2.account_manager = c.account_manager AND k.status IN "
        "('active','expiring')) AS live_contracts, (SELECT "
        "COALESCE(SUM(k.monthly_fee), 0) FROM contract k JOIN client c2 ON c2.id = "
        "k.client WHERE c2.account_manager = c.account_manager AND k.status IN "
        "('active','expiring')) AS monthly_fees, (SELECT COUNT(*) FROM client_invoice "
        "i JOIN contract k ON k.id = i.contract JOIN client c2 ON c2.id = k.client "
        "WHERE c2.account_manager = c.account_manager AND i.status = 'overdue') AS "
        "overdue_invoices, (SELECT COALESCE(SUM(i.total), 0) FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract JOIN client c2 ON c2.id = k.client "
        "WHERE c2.account_manager = c.account_manager AND i.status = 'overdue') AS "
        "overdue_total FROM client c GROUP BY c.account_manager ORDER BY monthly_fees "
        "DESC, manager"
    ),
    alert=("overdue_invoices", 0),
)
