"""Clients second review reports: country, tax, and funnel views.

Money stays integer cents; tax ratios are basis points computed with
multiplication before division, and live-fee totals use correlated
subqueries so client rows never fan out against contracts.
"""

from callline.reports_engine import report

report(
    "client_country_review",
    "clients",
    "Clients and live fees by country",
    (
        "SELECT c.country AS country, COUNT(*) AS clients, SUM(c.status = 'active') "
        "AS active_clients, SUM(c.credit_limit) AS credit_limits, (SELECT "
        "COALESCE(SUM(k.monthly_fee), 0) FROM contract k JOIN client c2 ON c2.id = "
        "k.client WHERE c2.country = c.country AND k.status IN ('active','expiring')) "
        "AS live_fees FROM client c GROUP BY c.country ORDER BY live_fees DESC, "
        "c.country"
    ),
)

report(
    "contract_status_value_review",
    "clients",
    "Contract value by lifecycle status",
    (
        "SELECT status, COUNT(*) AS contracts, SUM(seat_commitment) AS seats, "
        "SUM(monthly_fee) AS monthly_fees, SUM(monthly_fee) / COUNT(*) AS avg_fee, "
        "MIN(starts_on) AS first_start, MAX(ends_on) AS last_end FROM contract GROUP "
        "BY status ORDER BY status"
    ),
)

report(
    "invoice_tax_rate_review",
    "clients",
    "Invoice tax ratio by status",
    (
        "SELECT status, COUNT(*) AS invoices, SUM(subtotal) AS subtotal, SUM(tax) AS "
        "tax, SUM(total) AS total, SUM(tax) * 10000 / MAX(SUM(subtotal), 1) AS tax_bp "
        "FROM client_invoice GROUP BY status ORDER BY status"
    ),
)

report(
    "rate_card_effective_review",
    "clients",
    "Rate cards by effective horizon",
    (
        "SELECT CASE WHEN effective_from < :as_of THEN 'live' WHEN effective_from <= "
        "date(:as_of, '+90 days') THEN 'within_90' ELSE 'later' END AS horizon, "
        "COUNT(*) AS cards, SUM(status = 'active') AS active_cards, MIN(per_minute) "
        "AS min_per_minute, MAX(per_ticket) AS max_per_ticket FROM rate_card GROUP BY "
        "horizon ORDER BY horizon"
    ),
)

report(
    "credit_note_age_review",
    "clients",
    "Credit notes by reason with average value",
    (
        "SELECT reason, COUNT(*) AS notes, SUM(amount) AS amount, SUM(amount) / "
        "COUNT(*) AS avg_amount, SUM(status = 'applied') AS applied, MIN(issued_on) "
        "AS first_issued FROM credit_note GROUP BY reason ORDER BY amount DESC, "
        "reason"
    ),
)

report(
    "client_status_funnel_review",
    "clients",
    "Client funnel with live contract counts",
    (
        "SELECT c.status AS status, COUNT(*) AS clients, SUM(c.credit_limit) AS "
        "credit_limits, (SELECT COUNT(*) FROM contract k JOIN client c2 ON c2.id = "
        "k.client WHERE c2.status = c.status AND k.status IN ('active','expiring')) "
        "AS live_contracts FROM client c GROUP BY c.status ORDER BY c.status"
    ),
)
