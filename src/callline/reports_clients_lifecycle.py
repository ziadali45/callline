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
