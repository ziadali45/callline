"""Report declarations: clients insight depth.

Second-order client views: industry credit, contract seat load,
rate-card uplift bands, invoice ageing mix, line value mix,
credit-note load, client billing depth, and country exposure.
Money is integer cents; shares are basis points.
"""

from callline.reports_engine import report

report(
    "client_industry_credit",
    "clients",
    "Client credit by industry",
    (
        "SELECT industry, COUNT(*) AS clients, SUM(status = 'active') AS active, "
        "SUM(status = 'prospect') AS prospects, SUM(status = 'suspended') AS suspended, "
        "SUM(credit_limit) AS credit_limit_cents, MAX(credit_limit) AS max_credit_cents, "
        "COUNT(DISTINCT country) AS countries FROM client GROUP BY industry ORDER BY industry"
    ),
    alert=("suspended", 1),
)
report(
    "contract_seat_load_by_client",
    "clients",
    "Contract seat load by client",
    (
        "SELECT c.name AS client, COUNT(*) AS contracts, SUM(k.status = 'active') AS active, "
        "SUM(k.status = 'expiring') AS expiring, SUM(k.seat_commitment) AS seats, "
        "SUM(k.monthly_fee) AS monthly_fee_cents, SUM(k.service_hours) AS service_hours, "
        "SUM(k.monthly_fee) * 100 / MAX(SUM(k.seat_commitment), 1) AS fee_per_seat_x100 "
        "FROM contract k JOIN client c ON c.id = k.client GROUP BY c.name ORDER BY c.name"
    ),
    alert=("expiring", 1),
)
report(
    "rate_card_uplift_bands",
    "clients",
    "Rate cards by uplift band",
    (
        "SELECT CASE WHEN after_hours_uplift < 25 THEN 'under_25' "
        "WHEN after_hours_uplift <= 50 THEN 'uplift_25_50' ELSE 'over_50' END AS band, "
        "COUNT(*) AS rate_cards, SUM(status = 'active') AS active, "
        "SUM(per_minute) AS per_minute_cents, MAX(per_minute) AS max_per_minute_cents, "
        "SUM(per_ticket) AS per_ticket_cents FROM rate_card GROUP BY band ORDER BY band"
    ),
)
report(
    "invoice_ageing_mix_by_client",
    "clients",
    "Invoice ageing mix by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, SUM(i.status = 'issued') AS issued, "
        "SUM(i.status = 'overdue') AS overdue, SUM(i.status = 'paid') AS paid, "
        "SUM(CASE WHEN i.status IN ('issued','overdue') THEN i.total ELSE 0 END) "
        "AS outstanding_cents, "
        "SUM(i.total) AS total_cents FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract JOIN client c ON c.id = k.client "
        "GROUP BY c.name ORDER BY c.name"
    ),
    alert=("overdue", 1),
)
report(
    "invoice_line_value_mix",
    "clients",
    "Invoice line value by description",
    (
        "SELECT description, COUNT(*) AS lines, SUM(quantity) AS quantity, "
        "SUM(amount) AS amount_cents, MAX(unit_price) AS max_unit_price_cents, "
        "SUM(status = 'void') AS void_lines FROM invoice_line "
        "GROUP BY description ORDER BY description"
    ),
)
report(
    "credit_note_load_by_client",
    "clients",
    "Credit note load by client",
    (
        "SELECT c.name AS client, COUNT(*) AS credit_notes, SUM(n.status = 'issued') AS issued, "
        "SUM(n.status = 'applied') AS applied, SUM(n.amount) AS amount_cents, "
        "MAX(n.amount) AS max_amount_cents FROM credit_note n "
        "JOIN client_invoice i ON i.id = n.invoice JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client GROUP BY c.name ORDER BY c.name"
    ),
    alert=("issued", 2),
)
report(
    "client_billing_depth",
    "clients",
    "Billing depth by client",
    (
        "SELECT c.name AS client, "
        "(SELECT COUNT(*) FROM contract k WHERE k.client = c.id) AS contracts, "
        "(SELECT COUNT(*) FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE k.client = c.id) AS invoices, "
        "(SELECT COALESCE(SUM(i.total), 0) FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract WHERE k.client = c.id) AS invoiced_cents, "
        "c.credit_limit AS credit_limit_cents, c.status AS status FROM client c ORDER BY c.name"
    ),
)
report(
    "client_country_exposure",
    "clients",
    "Client exposure by country",
    (
        "SELECT country, COUNT(*) AS clients, SUM(status = 'active') AS active, "
        "SUM(credit_limit) AS credit_limit_cents, COUNT(DISTINCT industry) AS industries, "
        "SUM(status = 'churned') AS churned FROM client GROUP BY country ORDER BY country"
    ),
    alert=("churned", 1),
)
