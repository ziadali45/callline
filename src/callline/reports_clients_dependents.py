"""clients dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "client_dependents_audit",
    "clients",
    "client dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "contract_records, COALESCE(SUM(c0.status NOT IN ('ended')),0) AS contract_open, "
        "COALESCE(SUM(c0.monthly_fee),0) AS contract_monthly_fee_total, COUNT(DISTINCT c1.id) "
        "AS queue_records, COALESCE(SUM(c1.status NOT IN ('retired')),0) AS queue_open, "
        "COALESCE(SUM(c1.priority),0) AS queue_priority_total, COUNT(DISTINCT c2.id) AS "
        "campaign_records, COALESCE(SUM(c2.status NOT IN ('cancelled')),0) AS campaign_open, "
        "COALESCE(SUM(c2.budget),0) AS campaign_budget_total, COUNT(DISTINCT c3.id) AS "
        "complaint_records, COALESCE(SUM(c3.status NOT IN ('closed')),0) AS complaint_open FROM "
        "client t LEFT JOIN contract c0 ON c0.client = t.id LEFT JOIN queue c1 ON c1.client = "
        "t.id LEFT JOIN campaign c2 ON c2.client = t.id LEFT JOIN complaint c3 ON c3.client = "
        "t.id GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "contract_dependents_audit",
    "clients",
    "contract dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "rate_card_records, COALESCE(SUM(c0.status NOT IN ('superseded')),0) AS rate_card_open, "
        "COALESCE(SUM(c0.per_minute),0) AS rate_card_per_minute_total, COUNT(DISTINCT c1.id) AS "
        "client_invoice_records, COALESCE(SUM(c1.status NOT IN ('void')),0) AS "
        "client_invoice_open, COALESCE(SUM(c1.subtotal),0) AS client_invoice_subtotal_total "
        "FROM contract t LEFT JOIN rate_card c0 ON c0.contract = t.id LEFT JOIN client_invoice "
        "c1 ON c1.contract = t.id GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "contract_parent_context_audit",
    "clients",
    "contract records in client context",
    (
        "SELECT p.code AS client_code, p.status AS client_status, t.status AS status, COUNT(*) "
        "AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM contract),1) AS share_bp, "
        "COALESCE(SUM(t.monthly_fee),0) AS total_monthly_fee, COALESCE(MAX(t.monthly_fee),0) AS "
        "max_monthly_fee, COALESCE(SUM(t.seat_commitment),0) AS total_seat_commitment, "
        "COALESCE(MAX(t.seat_commitment),0) AS max_seat_commitment FROM contract t LEFT JOIN "
        "client p ON p.id = t.client GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "rate_card_parent_context_audit",
    "clients",
    "rate card records in contract context",
    (
        "SELECT p.code AS contract_code, p.status AS contract_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM rate_card),1) AS "
        "share_bp, COALESCE(SUM(t.per_minute),0) AS total_per_minute, "
        "COALESCE(MAX(t.per_minute),0) AS max_per_minute, COALESCE(SUM(t.per_ticket),0) AS "
        "total_per_ticket, COALESCE(MAX(t.per_ticket),0) AS max_per_ticket FROM rate_card t "
        "LEFT JOIN contract p ON p.id = t.contract GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "client_invoice_dependents_audit",
    "clients",
    "client invoice dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(DISTINCT t.id) AS records, COUNT(DISTINCT c0.id) AS "
        "invoice_line_records, COALESCE(SUM(c0.status NOT IN ('void')),0) AS invoice_line_open, "
        "COALESCE(SUM(c0.quantity),0) AS invoice_line_quantity_total, COUNT(DISTINCT c1.id) AS "
        "credit_note_records, COALESCE(SUM(c1.status NOT IN ('void')),0) AS credit_note_open, "
        "COALESCE(SUM(c1.amount),0) AS credit_note_amount_total FROM client_invoice t LEFT JOIN "
        "invoice_line c0 ON c0.invoice = t.id LEFT JOIN credit_note c1 ON c1.invoice = t.id "
        "GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "client_invoice_parent_context_audit",
    "clients",
    "client invoice records in contract context",
    (
        "SELECT p.code AS contract_code, p.status AS contract_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM client_invoice),1) "
        "AS share_bp, COALESCE(SUM(t.subtotal),0) AS total_subtotal, "
        "COALESCE(MAX(t.subtotal),0) AS max_subtotal, COALESCE(SUM(t.tax),0) AS total_tax, "
        "COALESCE(MAX(t.tax),0) AS max_tax FROM client_invoice t LEFT JOIN contract p ON p.id = "
        "t.contract GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "invoice_line_parent_context_audit",
    "clients",
    "invoice line records in client invoice context",
    (
        "SELECT p.code AS invoice_code, p.status AS invoice_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM invoice_line),1) AS "
        "share_bp, COALESCE(SUM(t.quantity),0) AS total_quantity, COALESCE(MAX(t.quantity),0) "
        "AS max_quantity, COALESCE(SUM(t.unit_price),0) AS total_unit_price, "
        "COALESCE(MAX(t.unit_price),0) AS max_unit_price FROM invoice_line t LEFT JOIN "
        "client_invoice p ON p.id = t.invoice GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "credit_note_parent_context_audit",
    "clients",
    "credit note records in client invoice context",
    (
        "SELECT p.code AS invoice_code, p.status AS invoice_status, t.status AS status, "
        "COUNT(*) AS records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM credit_note),1) AS "
        "share_bp, COALESCE(SUM(t.amount),0) AS total_amount, COALESCE(MAX(t.amount),0) AS "
        "max_amount FROM credit_note t LEFT JOIN client_invoice p ON p.id = t.invoice GROUP BY "
        "p.code, p.status, t.status ORDER BY records DESC, p.code, t.status "
    ),
)
