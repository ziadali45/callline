"""Report declarations: clients depth views.

Second-order client views: manager client load, contract term
load, rate-card contract load, invoice period load, line invoice
load, credit-note invoice load, client contract depth, and
industry invoice depth. Money is integer cents.
"""

from callline.reports_engine import report

report(
    "manager_client_load",
    "clients",
    "Clients by account manager",
    (
        "SELECT COALESCE(account_manager, 'unassigned') AS manager, COUNT(*) AS clients, "
        "SUM(status = 'active') AS active, SUM(credit_limit) AS credit_limit_cents "
        "FROM client GROUP BY manager ORDER BY manager"
    ),
)
report(
    "contract_term_load",
    "clients",
    "Contracts by seat commitment",
    (
        "SELECT seat_commitment, COUNT(*) AS contracts, SUM(monthly_fee) AS monthly_fee_cents, "
        "SUM(status = 'active') AS active FROM contract "
        "GROUP BY seat_commitment ORDER BY seat_commitment"
    ),
)
report(
    "rate_card_contract_load",
    "clients",
    "Rate cards by contract",
    (
        "SELECT k.name AS contract, COUNT(*) AS rate_cards, MAX(r.per_minute) AS max_per_minute, "
        "SUM(r.status = 'active') AS active FROM rate_card r "
        "JOIN contract k ON k.id = r.contract GROUP BY k.name ORDER BY k.name"
    ),
)
report(
    "invoice_period_load",
    "clients",
    "Invoices by period",
    (
        "SELECT period_start, COUNT(*) AS invoices, SUM(total) AS total_cents, "
        "SUM(status = 'paid') AS paid, SUM(status = 'overdue') AS overdue "
        "FROM client_invoice GROUP BY period_start ORDER BY period_start"
    ),
    alert=("overdue", 1),
)
report(
    "line_invoice_load",
    "clients",
    "Invoice lines by invoice",
    (
        "SELECT i.code AS invoice, COUNT(*) AS lines, SUM(l.amount) AS amount_cents, "
        "SUM(l.quantity) AS quantity FROM invoice_line l "
        "JOIN client_invoice i ON i.id = l.invoice GROUP BY i.code ORDER BY i.code"
    ),
)
report(
    "credit_note_invoice_load",
    "clients",
    "Credit notes by invoice",
    (
        "SELECT i.code AS invoice, COUNT(*) AS credit_notes, SUM(n.amount) AS amount_cents, "
        "SUM(n.status = 'applied') AS applied FROM credit_note n "
        "JOIN client_invoice i ON i.id = n.invoice GROUP BY i.code ORDER BY i.code"
    ),
)
report(
    "client_contract_view",
    "clients",
    "Contract depth by client",
    (
        "SELECT c.name AS client, COUNT(*) AS contracts, SUM(k.seat_commitment) AS seats, "
        "SUM(k.monthly_fee) AS monthly_fee_cents FROM contract k "
        "JOIN client c ON c.id = k.client GROUP BY c.name ORDER BY c.name"
    ),
)
report(
    "industry_invoice_depth",
    "clients",
    "Invoice depth by industry",
    (
        "SELECT c.industry AS industry, COUNT(*) AS invoices, SUM(i.total) AS total_cents, "
        "SUM(i.status = 'overdue') AS overdue FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract JOIN client c ON c.id = k.client "
        "GROUP BY c.industry ORDER BY c.industry"
    ),
    alert=("overdue", 1),
)
