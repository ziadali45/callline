"""Clients-desk lifecycle reports: coverage, cadence, and intensity.

Second half of the clients desk, split at the lifecycle seam: rate-card
coverage and uplift ownership, manager expiry load, contract depth,
invoice cadence, credit-note reasons, and seat/hour intensity. Ratios
are integer basis points and ages are whole days from ``unixepoch``
differences at the caller-supplied ``:as_of``.
"""

from callline.reports_engine import report

report(
    "rate_card_coverage_by_contract",
    "clients",
    "Rate card coverage state for every live contract",
    (
        "SELECT k.name AS contract, c.name AS client, k.status AS contract_status, "
        "k.seat_commitment AS seats, k.service_hours AS service_hours, "
        "COALESCE(SUM(r.status = 'active'), 0) AS active_cards, "
        "COALESCE(SUM(r.status = 'draft'), 0) AS draft_cards, "
        "COALESCE(SUM(r.status = 'superseded'), 0) AS superseded_cards, "
        "MAX(CASE WHEN r.status = 'active' "
        "THEN r.effective_from END) AS latest_active_from, COALESCE(MAX(CASE WHEN r.status = "
        "'active' THEN r.after_hours_uplift END), 0) AS max_active_uplift_pct, "
        "COALESCE(SUM(r.status = 'active'), 0) = 0 AS uncovered, "
        "CASE WHEN COALESCE(SUM(r.status = 'active'), 0) > 0 "
        "THEN 'covered' WHEN COALESCE(SUM(r.status = 'draft'), 0) > 0 THEN 'draft_pending' ELSE "
        "'uncovered' END AS coverage_state FROM contract k JOIN client c ON c.id = k.client "
        "LEFT JOIN rate_card r ON r.contract = k.id WHERE k.status IN ('active','expiring') "
        "GROUP BY k.name, c.name, k.status, k.seat_commitment, k.service_hours "
        "ORDER BY uncovered DESC, seats DESC, contract"
    ),
    alert=("uncovered", 0),
)

report(
    "rate_card_uplift_by_manager",
    "clients",
    "Active rate card uplift exposure by account manager",
    (
        "SELECT COALESCE(c.account_manager, 'unassigned') AS manager, COUNT(*) AS "
        "active_cards, COUNT(DISTINCT r.contract) AS contracts, COUNT(DISTINCT c.id) AS "
        "clients, SUM(r.after_hours_uplift) * 100 / COUNT(*) AS avg_uplift_x100, "
        "MAX(r.after_hours_uplift) AS max_uplift_pct, MIN(r.after_hours_uplift) AS "
        "min_uplift_pct, SUM(r.after_hours_uplift >= 40) AS high_uplift_cards, COUNT(*) * "
        "10000 / MAX((SELECT COUNT(*) FROM rate_card WHERE status = 'active'), 1) AS "
        "card_share_bp FROM rate_card r JOIN contract k ON k.id = r.contract JOIN client c "
        "ON c.id = k.client WHERE r.status = 'active' GROUP BY manager "
        "ORDER BY avg_uplift_x100 DESC, manager"
    ),
    alert=("max_uplift_pct", 50),
)

report(
    "manager_expiry_load",
    "clients",
    "Expiry and coverage risk load by account manager",
    (
        "SELECT COALESCE(c.account_manager, 'unassigned') AS manager, COUNT(*) AS "
        "live_contracts, COUNT(DISTINCT c.id) AS clients, SUM(k.status = 'expiring') AS "
        "expiring_contracts, SUM(k.ends_on < :as_of) AS past_end_contracts, "
        "SUM((unixepoch(k.ends_on) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 90) AS "
        "ending_within_90, SUM(NOT EXISTS (SELECT 1 FROM rate_card r WHERE r.contract = k.id "
        "AND r.status = 'active')) AS uncovered_contracts, SUM(k.seat_commitment) AS seats, "
        "SUM(CASE WHEN k.status = 'expiring' OR k.ends_on < :as_of OR NOT EXISTS (SELECT 1 "
        "FROM rate_card r WHERE r.contract = k.id AND r.status = 'active') THEN "
        "k.seat_commitment ELSE 0 END) AS seats_at_risk, MIN(k.ends_on) AS nearest_end "
        "FROM contract k JOIN client c ON c.id = k.client "
        "WHERE k.status IN ('active','expiring') GROUP BY manager "
        "ORDER BY seats_at_risk DESC, manager"
    ),
    alert=("past_end_contracts", 0),
)

report(
    "client_contract_depth",
    "clients",
    "Contract depth and lifecycle spread by client",
    (
        "SELECT c.name AS client, c.status AS status, COUNT(k.id) AS contracts, "
        "COALESCE(SUM(k.status IN ('active','expiring')), 0) AS live_contracts, "
        "COALESCE(SUM(k.status = 'draft'), 0) AS draft_contracts, "
        "COALESCE(SUM(k.status = 'ended'), 0) AS ended_contracts, COALESCE(SUM(CASE WHEN "
        "k.status IN ('active','expiring') THEN k.seat_commitment ELSE 0 END), 0) AS "
        "live_seats, COALESCE(SUM(CASE WHEN k.status = 'draft' THEN k.seat_commitment "
        "ELSE 0 END), 0) AS draft_seats, MIN(k.starts_on) AS first_start, MAX(k.ends_on) AS "
        "latest_end, CASE WHEN COALESCE(SUM(k.status IN ('active','expiring')), 0) > 1 THEN "
        "'multi_live' WHEN COALESCE(SUM(k.status IN ('active','expiring')), 0) = 1 THEN "
        "'single_live' WHEN COALESCE(SUM(k.status = 'draft'), 0) > 0 THEN 'draft_only' "
        "WHEN COUNT(k.id) > 0 THEN 'ended_only' ELSE 'no_contracts' END AS depth_state "
        "FROM client c LEFT JOIN contract k ON k.client = c.id GROUP BY c.name, c.status "
        "ORDER BY contracts DESC, client"
    ),
    alert=("contracts", 1),
)

report(
    "invoice_cadence_by_client",
    "clients",
    "Invoice cadence and open billing state by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, COUNT(DISTINCT i.contract) AS "
        "contracts, COUNT(DISTINCT i.period_start) AS periods, SUM(i.status = 'paid') AS "
        "paid_invoices, SUM(i.status = 'issued') AS issued_invoices, "
        "SUM(i.status = 'overdue') AS overdue_invoices, SUM(i.status = 'draft') AS "
        "draft_invoices, MAX(i.period_end) AS latest_period_end, MIN(CASE WHEN i.status IN "
        "('draft','issued','overdue') THEN i.due_on END) AS earliest_open_due, "
        "COUNT(DISTINCT i.period_start) * 10000 / COUNT(*) AS period_coverage_bp, CASE WHEN "
        "SUM(i.status = 'overdue') > 0 THEN 'attention' WHEN SUM(i.status = 'draft') > 0 "
        "THEN 'drafting' ELSE 'current' END AS cadence_state FROM client_invoice i JOIN "
        "contract k ON k.id = i.contract JOIN client c ON c.id = k.client GROUP BY c.name "
        "ORDER BY invoices DESC, client"
    ),
    alert=("overdue_invoices", 0),
)

report(
    "credit_note_reason_mix",
    "clients",
    "Credit note volume and state mix by reason",
    (
        "SELECT n.reason AS reason, COUNT(*) AS notes, COUNT(DISTINCT c.id) AS clients, "
        "COUNT(DISTINCT n.invoice) AS invoices, SUM(n.status = 'draft') AS draft_notes, "
        "SUM(n.status = 'issued') AS issued_notes, SUM(n.status = 'applied') AS "
        "applied_notes, SUM(n.status = 'void') AS void_notes, SUM(n.amount) AS total_cents, "
        "SUM(CASE WHEN n.status = 'applied' THEN n.amount ELSE 0 END) AS applied_cents, "
        "SUM(CASE WHEN n.status = 'issued' THEN n.amount ELSE 0 END) AS open_cents, "
        "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM credit_note), 1) AS share_bp, "
        "MAX(n.issued_on) AS latest_issued_on FROM credit_note n JOIN client_invoice i ON "
        "i.id = n.invoice JOIN contract k ON k.id = i.contract JOIN client c ON c.id = "
        "k.client GROUP BY n.reason ORDER BY notes DESC, reason"
    ),
    alert=("open_cents", 1500),
)

report(
    "invoice_line_mix_by_client",
    "clients",
    "Invoice line composition and void share by client",
    (
        "SELECT c.name AS client, COUNT(*) AS lines, SUM(l.status = 'open') AS open_lines, "
        "SUM(l.status = 'void') AS void_lines, COUNT(DISTINCT l.description) AS descriptions, "
        "COUNT(DISTINCT l.invoice) AS invoices, SUM(CASE WHEN l.status = 'open' THEN "
        "l.quantity ELSE 0 END) AS open_quantity, SUM(CASE WHEN l.status = 'open' THEN "
        "l.amount ELSE 0 END) AS open_amount_cents, SUM(CASE WHEN l.status = 'open' THEN "
        "l.quantity ELSE 0 END) * 100 / MAX(SUM(l.status = 'open'), 1) AS "
        "avg_open_quantity_x100, SUM(l.status = 'void') * 10000 / COUNT(*) AS void_bp, "
        "CASE WHEN SUM(l.status = 'void') > 0 THEN 'has_void' ELSE 'clean' END AS line_state "
        "FROM invoice_line l JOIN client_invoice i ON i.id = l.invoice JOIN contract k ON "
        "k.id = i.contract JOIN client c ON c.id = k.client GROUP BY c.name "
        "ORDER BY lines DESC, client"
    ),
    alert=("void_lines", 0),
)

report(
    "seat_hour_intensity_by_client",
    "clients",
    "Service hour intensity per committed seat by client",
    (
        "SELECT c.name AS client, COUNT(*) AS live_contracts, SUM(k.seat_commitment) AS "
        "seats, SUM(k.service_hours) AS service_hours, SUM(k.service_hours) * 100 / "
        "SUM(k.seat_commitment) AS hours_per_seat_x100, SUM(k.seat_commitment) * 100 / "
        "COUNT(*) AS seats_per_contract_x100, MAX(k.service_hours * 100 / "
        "k.seat_commitment) AS peak_contract_intensity_x100, CASE WHEN "
        "SUM(k.service_hours) * 100 / SUM(k.seat_commitment) >= 600 THEN 'high' WHEN "
        "SUM(k.service_hours) * 100 / SUM(k.seat_commitment) >= 450 THEN 'standard' ELSE "
        "'lean' END AS intensity_state FROM contract k JOIN client c ON c.id = k.client "
        "WHERE k.status IN ('active','expiring') GROUP BY c.name "
        "ORDER BY hours_per_seat_x100 DESC, seats DESC, client"
    ),
    alert=("hours_per_seat_x100", 550),
)
