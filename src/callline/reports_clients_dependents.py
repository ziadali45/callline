"""clients dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "client_dependents_audit",
    "clients",
    "client dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM contract WHERE "
        "client = t.id) AS contract_records, (SELECT COUNT(*) FROM contract WHERE client = t.id "
        "AND status NOT IN ('ended')) AS contract_open, (SELECT COALESCE(SUM(monthly_fee),0) "
        "FROM contract WHERE client = t.id) AS contract_monthly_fee_total, (SELECT COUNT(*) "
        "FROM queue WHERE client = t.id) AS queue_records, (SELECT COUNT(*) FROM queue WHERE "
        "client = t.id AND status NOT IN ('retired')) AS queue_open, (SELECT "
        "COALESCE(SUM(priority),0) FROM queue WHERE client = t.id) AS queue_priority_total, "
        "(SELECT COUNT(*) FROM campaign WHERE client = t.id) AS campaign_records, (SELECT "
        "COUNT(*) FROM campaign WHERE client = t.id AND status NOT IN ('cancelled')) AS "
        "campaign_open, (SELECT COALESCE(SUM(budget),0) FROM campaign WHERE client = t.id) AS "
        "campaign_budget_total, (SELECT COUNT(*) FROM complaint WHERE client = t.id) AS "
        "complaint_records, (SELECT COUNT(*) FROM complaint WHERE client = t.id AND status NOT "
        "IN ('closed')) AS complaint_open FROM client t GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "contract_dependents_audit",
    "clients",
    "contract dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM rate_card WHERE "
        "contract = t.id) AS rate_card_records, (SELECT COUNT(*) FROM rate_card WHERE contract "
        "= t.id AND status NOT IN ('superseded')) AS rate_card_open, (SELECT "
        "COALESCE(SUM(per_minute),0) FROM rate_card WHERE contract = t.id) AS "
        "rate_card_per_minute_total, (SELECT COUNT(*) FROM client_invoice WHERE contract = "
        "t.id) AS client_invoice_records, (SELECT COUNT(*) FROM client_invoice WHERE contract = "
        "t.id AND status NOT IN ('void')) AS client_invoice_open, (SELECT "
        "COALESCE(SUM(subtotal),0) FROM client_invoice WHERE contract = t.id) AS "
        "client_invoice_subtotal_total FROM contract t GROUP BY t.status ORDER BY t.status "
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
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM invoice_line "
        "WHERE invoice = t.id) AS invoice_line_records, (SELECT COUNT(*) FROM invoice_line "
        "WHERE invoice = t.id AND status NOT IN ('void')) AS invoice_line_open, (SELECT "
        "COALESCE(SUM(quantity),0) FROM invoice_line WHERE invoice = t.id) AS "
        "invoice_line_quantity_total, (SELECT COUNT(*) FROM credit_note WHERE invoice = t.id) "
        "AS credit_note_records, (SELECT COUNT(*) FROM credit_note WHERE invoice = t.id AND "
        "status NOT IN ('void')) AS credit_note_open, (SELECT COALESCE(SUM(amount),0) FROM "
        "credit_note WHERE invoice = t.id) AS credit_note_amount_total FROM client_invoice t "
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
