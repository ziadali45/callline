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
