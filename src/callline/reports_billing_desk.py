"""Report declarations: billing desk depth over clients and contracts.

Second-order views the base client reports do not give: credit
utilisation, seat coverage against the agents actually handling a
client's queues, rate-card uplift exposure, overdue and revenue
concentration, credit-note and tax ratios, invoice-line mix, the
contract expiry pipeline, and per-client invoice status mix. Ratios
are integer basis points by cross-multiplication (``part * 10000 /
whole``) so figures stay exact; money is integer cents and times
arrive as the bound ``:as_of`` parameter, never the wall clock.
"""

from callline.reports_engine import report

report(
    "billing_credit_utilisation_by_client",
    "clients",
    "Credit limit utilisation by client",
    (
        "SELECT c.name AS client, c.status AS status, c.credit_limit AS limit_cents, "
        "COUNT(DISTINCT i.id) AS outstanding_invoices, "
        "COALESCE(SUM(i.total), 0) AS outstanding_cents, "
        "c.credit_limit - COALESCE(SUM(i.total), 0) AS headroom_cents, "
        "CASE WHEN c.credit_limit > 0 THEN "
        "(COALESCE(SUM(i.total), 0) * 10000) / c.credit_limit ELSE 0 END "
        "AS utilisation_bp FROM client c LEFT JOIN contract k ON k.client = c.id "
        "LEFT JOIN client_invoice i ON i.contract = k.id "
        "AND i.status IN ('issued', 'overdue') "
        "GROUP BY c.name, c.status, c.credit_limit "
        "ORDER BY utilisation_bp DESC, c.name"
    ),
    alert=("utilisation_bp", 8000),
)

report(
    "billing_contract_seat_coverage",
    "clients",
    "Contract seat commitment against agents on client queues",
    (
        "SELECT k.name AS contract, c.name AS client, k.seat_commitment AS seats, "
        "COUNT(DISTINCT q.id) AS queues, "
        "COUNT(DISTINCT ca.agent) AS agents_on_calls, "
        "COUNT(DISTINCT t.agent) AS agents_on_tickets, "
        "k.seat_commitment - COUNT(DISTINCT ca.agent) AS seat_shortfall, "
        "CASE WHEN k.seat_commitment > 0 THEN "
        "(COUNT(DISTINCT ca.agent) * 10000) / k.seat_commitment ELSE 0 END "
        "AS coverage_bp FROM contract k JOIN client c ON c.id = k.client "
        "LEFT JOIN queue q ON q.client = c.id AND q.status = 'active' "
        "LEFT JOIN call ca ON ca.queue = q.id AND ca.agent IS NOT NULL "
        "AND ca.status = 'completed' "
        "LEFT JOIN ticket t ON t.queue = q.id AND t.agent IS NOT NULL "
        "WHERE k.status IN ('active', 'expiring') "
        "GROUP BY k.name, c.name, k.seat_commitment "
        "ORDER BY seat_shortfall DESC, k.name"
    ),
    alert=("seat_shortfall", 0),
)

report(
    "billing_rate_uplift_exposure",
    "clients",
    "After-hours uplift exposure by contract",
    (
        "SELECT k.name AS contract, c.name AS client, COUNT(*) AS active_cards, "
        "MAX(r.after_hours_uplift) AS max_uplift_pct, "
        "SUM((r.per_minute * r.after_hours_uplift) / 100) AS minute_uplift_cents, "
        "SUM((r.per_ticket * r.after_hours_uplift) / 100) AS ticket_uplift_cents, "
        "SUM(r.per_minute) AS per_minute_cents, SUM(r.per_ticket) AS per_ticket_cents "
        "FROM rate_card r JOIN contract k ON k.id = r.contract "
        "JOIN client c ON c.id = k.client WHERE r.status = 'active' "
        "GROUP BY k.name, c.name ORDER BY max_uplift_pct DESC, k.name"
    ),
    alert=("max_uplift_pct", 50),
)

report(
    "billing_overdue_concentration",
    "clients",
    "Overdue balance concentration by client",
    (
        "SELECT c.name AS client, COUNT(*) AS overdue_invoices, "
        "SUM(i.total) AS overdue_cents, "
        "(SUM(i.total) * 10000) / (SELECT SUM(total) FROM client_invoice "
        "WHERE status = 'overdue') AS share_bp, "
        "MIN(i.due_on) AS oldest_due_on, "
        "MAX((unixepoch(:as_of) - unixepoch(i.due_on)) / 86400) AS oldest_days "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client WHERE i.status = 'overdue' "
        "GROUP BY c.name ORDER BY overdue_cents DESC, c.name"
    ),
    alert=("share_bp", 5000),
)

report(
    "billing_credit_note_ratio_by_client",
    "clients",
    "Applied credit against billed revenue by client",
    (
        "SELECT c.name AS client, b.billed_cents AS billed_cents, "
        "COALESCE(n.notes, 0) AS applied_notes, "
        "COALESCE(n.credit_cents, 0) AS credit_cents, "
        "CASE WHEN b.billed_cents > 0 THEN "
        "(COALESCE(n.credit_cents, 0) * 10000) / b.billed_cents ELSE 0 END "
        "AS credit_ratio_bp FROM client c JOIN ("
        "SELECT k.client AS client_id, SUM(i.total) AS billed_cents "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE i.status IN ('issued', 'overdue', 'paid') GROUP BY k.client"
        ") b ON b.client_id = c.id LEFT JOIN ("
        "SELECT k.client AS client_id, COUNT(*) AS notes, SUM(n.amount) AS credit_cents "
        "FROM credit_note n JOIN client_invoice i ON i.id = n.invoice "
        "JOIN contract k ON k.id = i.contract WHERE n.status = 'applied' "
        "GROUP BY k.client"
        ") n ON n.client_id = c.id ORDER BY credit_ratio_bp DESC, c.name"
    ),
    alert=("credit_ratio_bp", 1000),
)

report(
    "billing_invoice_line_mix",
    "clients",
    "Open invoice line mix by description",
    (
        "SELECT l.description AS description, COUNT(*) AS lines, "
        "SUM(l.quantity) AS quantity, SUM(l.amount) AS amount_cents, "
        "SUM(l.amount) / SUM(l.quantity) AS avg_unit_cents, "
        "(SUM(l.amount) * 10000) / (SELECT SUM(l2.amount) FROM invoice_line l2 "
        "JOIN client_invoice i2 ON i2.id = l2.invoice WHERE l2.status = 'open' "
        "AND i2.status IN ('issued', 'overdue', 'paid')) AS share_bp "
        "FROM invoice_line l JOIN client_invoice i ON i.id = l.invoice "
        "WHERE l.status = 'open' AND i.status IN ('issued', 'overdue', 'paid') "
        "GROUP BY l.description ORDER BY amount_cents DESC, l.description"
    ),
    alert=("share_bp", 6000),
)

report(
    "billing_contract_expiry_pipeline",
    "clients",
    "Contract expiry pipeline by horizon band",
    (
        "SELECT CASE WHEN (unixepoch(k.ends_on) - unixepoch(:as_of)) / 86400 <= 30 "
        "THEN '0-30' WHEN (unixepoch(k.ends_on) - unixepoch(:as_of)) / 86400 <= 90 "
        "THEN '31-90' WHEN (unixepoch(k.ends_on) - unixepoch(:as_of)) / 86400 <= 180 "
        "THEN '91-180' ELSE '180+' END AS band, COUNT(*) AS contracts, "
        "SUM(k.monthly_fee) AS monthly_fee_cents, SUM(k.seat_commitment) AS seats, "
        "(SUM(k.monthly_fee) * 10000) / (SELECT SUM(monthly_fee) FROM contract "
        "WHERE status IN ('active', 'expiring') AND ends_on >= :as_of) AS fee_share_bp "
        "FROM contract k WHERE k.status IN ('active', 'expiring') "
        "AND k.ends_on >= :as_of GROUP BY band "
        "ORDER BY MIN(k.ends_on)"
    ),
    alert=("monthly_fee_cents", 500000),
)

report(
    "billing_client_revenue_concentration",
    "clients",
    "Billed revenue concentration by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, SUM(i.total) AS billed_cents, "
        "(SUM(i.total) * 10000) / (SELECT SUM(total) FROM client_invoice "
        "WHERE status IN ('issued', 'overdue', 'paid')) AS share_bp, "
        "(SUM(SUM(i.total)) OVER (ORDER BY SUM(i.total) DESC, c.name) * 10000) / "
        "(SELECT SUM(total) FROM client_invoice "
        "WHERE status IN ('issued', 'overdue', 'paid')) AS cumulative_bp "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client "
        "WHERE i.status IN ('issued', 'overdue', 'paid') "
        "GROUP BY c.name ORDER BY billed_cents DESC, c.name"
    ),
    alert=("share_bp", 4000),
)

report(
    "billing_invoice_status_mix_by_client",
    "clients",
    "Invoice status mix by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, "
        "SUM(CASE WHEN i.status = 'draft' THEN i.total ELSE 0 END) AS draft_cents, "
        "SUM(CASE WHEN i.status = 'issued' THEN i.total ELSE 0 END) AS issued_cents, "
        "SUM(CASE WHEN i.status = 'overdue' THEN i.total ELSE 0 END) AS overdue_cents, "
        "SUM(CASE WHEN i.status = 'paid' THEN i.total ELSE 0 END) AS paid_cents, "
        "SUM(CASE WHEN i.status = 'void' THEN i.total ELSE 0 END) AS void_cents, "
        "CASE WHEN SUM(CASE WHEN i.status != 'void' THEN i.total ELSE 0 END) > 0 THEN "
        "(SUM(CASE WHEN i.status = 'paid' THEN i.total ELSE 0 END) * 10000) / "
        "SUM(CASE WHEN i.status != 'void' THEN i.total ELSE 0 END) ELSE 0 END "
        "AS paid_bp FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client GROUP BY c.name "
        "ORDER BY overdue_cents DESC, c.name"
    ),
    alert=("overdue_cents", 0),
)

report(
    "billing_tax_ratio_by_client",
    "clients",
    "Tax share of billed subtotal by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, "
        "SUM(i.subtotal) AS subtotal_cents, SUM(i.tax) AS tax_cents, "
        "SUM(i.total) AS total_cents, "
        "CASE WHEN SUM(i.subtotal) > 0 THEN (SUM(i.tax) * 10000) / SUM(i.subtotal) "
        "ELSE 0 END AS tax_bp FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract JOIN client c ON c.id = k.client "
        "WHERE i.status IN ('issued', 'overdue', 'paid') GROUP BY c.name "
        "ORDER BY tax_bp DESC, c.name"
    ),
    alert=("tax_bp", 2500),
)
