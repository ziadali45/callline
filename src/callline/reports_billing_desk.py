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
