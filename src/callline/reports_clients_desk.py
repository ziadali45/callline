"""Clients-desk reports: account management depth, not money ageing.

Contract lifecycle, seat and service-hour commitments, rate-card
coverage, and client health/concentration counted in contracts, seats,
and hours. Ratios are integer basis points (multiplication before
division) and ages are whole days from ``unixepoch`` differences at the
caller-supplied ``:as_of``; a live contract is active or expiring.
"""

from callline.reports_engine import report

report(
    "client_portfolio_by_manager",
    "clients",
    "Client portfolio load by account manager",
    (
        "WITH live AS (SELECT client, COUNT(*) AS contracts, SUM(seat_commitment) AS seats, "
        "SUM(service_hours) AS hours FROM contract WHERE status IN ('active','expiring') "
        "GROUP BY client) SELECT COALESCE(c.account_manager, 'unassigned') AS manager, "
        "COUNT(*) AS clients, SUM(c.status = 'active') AS active_clients, "
        "SUM(c.status = 'prospect') AS prospects, SUM(c.status = 'suspended') AS "
        "suspended_clients, SUM(c.status = 'churned') AS churned_clients, "
        "COALESCE(SUM(l.contracts), 0) AS live_contracts, COALESCE(SUM(l.seats), 0) AS seats, "
        "COALESCE(SUM(l.hours), 0) AS service_hours, COALESCE(SUM(l.seats), 0) * 10000 / "
        "MAX((SELECT SUM(seat_commitment) FROM contract WHERE status IN "
        "('active','expiring')), 1) AS seat_share_bp FROM client c LEFT JOIN live l "
        "ON l.client = c.id GROUP BY manager ORDER BY seats DESC, manager"
    ),
    alert=("suspended_clients", 0),
)

report(
    "client_health_flags",
    "clients",
    "Client health flags from contracts, coverage, and invoices",
    (
        "WITH live AS (SELECT k.client AS client, COUNT(*) AS contracts, "
        "SUM(k.status = 'expiring') AS expiring, SUM(k.ends_on < :as_of) AS past_end, "
        "SUM(NOT EXISTS (SELECT 1 FROM rate_card r WHERE r.contract = k.id "
        "AND r.status = 'active')) AS uncovered FROM contract k "
        "WHERE k.status IN ('active','expiring') GROUP BY k.client), "
        "inv AS (SELECT k.client AS client, SUM(i.status = 'overdue') AS overdue, "
        "SUM(i.status = 'draft') AS drafts FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract GROUP BY k.client) "
        "SELECT c.name AS client, c.status AS status, COALESCE(l.contracts, 0) AS "
        "live_contracts, COALESCE(l.expiring, 0) AS expiring_contracts, "
        "COALESCE(l.past_end, 0) AS past_end_contracts, COALESCE(l.uncovered, 0) AS "
        "uncovered_contracts, COALESCE(v.overdue, 0) AS overdue_invoices, "
        "COALESCE(v.drafts, 0) AS draft_invoices, "
        "(c.status = 'suspended') * 3 + COALESCE(l.uncovered, 0) * 2 + "
        "COALESCE(v.overdue, 0) * 2 + COALESCE(l.past_end, 0) * 2 + "
        "COALESCE(l.expiring, 0) + COALESCE(v.drafts, 0) + "
        "(c.status = 'active' AND COALESCE(l.contracts, 0) = 0) * 3 AS risk_points, "
        "CASE WHEN c.status = 'churned' THEN 'churned' WHEN c.status = 'suspended' "
        "THEN 'suspended' WHEN c.status = 'prospect' THEN 'prospect' "
        "WHEN COALESCE(l.contracts, 0) = 0 THEN 'no_live_contract' "
        "WHEN COALESCE(l.uncovered, 0) > 0 THEN 'rate_gap' "
        "WHEN COALESCE(v.overdue, 0) > 0 OR COALESCE(l.expiring, 0) > 0 "
        "OR COALESCE(l.past_end, 0) > 0 THEN 'attention' ELSE 'healthy' END AS health_state "
        "FROM client c LEFT JOIN live l ON l.client = c.id "
        "LEFT JOIN inv v ON v.client = c.id ORDER BY risk_points DESC, client"
    ),
    alert=("risk_points", 5),
)

report(
    "client_seat_concentration",
    "clients",
    "Live seat and hour concentration by client",
    (
        "WITH live AS (SELECT c.name AS client, COUNT(*) AS contracts, "
        "SUM(k.seat_commitment) AS seats, SUM(k.service_hours) AS hours FROM contract k "
        "JOIN client c ON c.id = k.client WHERE k.status IN ('active','expiring') "
        "GROUP BY c.name) SELECT client, contracts AS live_contracts, seats, "
        "hours AS service_hours, seats * 10000 / (SELECT SUM(seats) FROM live) AS "
        "seat_share_bp, hours * 10000 / (SELECT SUM(hours) FROM live) AS hour_share_bp, "
        "SUM(seats) OVER (ORDER BY seats DESC, client) * 10000 / "
        "(SELECT SUM(seats) FROM live) AS cumulative_seat_bp FROM live "
        "ORDER BY seats DESC, client"
    ),
    alert=("seat_share_bp", 3000),
)

report(
    "contract_term_bands",
    "clients",
    "Live contracts by committed term length band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-90', 0, 90), ('91-180', 91, 180), "
        "('181-365', 181, 365), ('366+', 366, 100000)) SELECT b.band AS band, "
        "COUNT(k.id) AS contracts, COALESCE(SUM(k.status IN ('active','expiring')), 0) AS "
        "live_contracts, COALESCE(SUM(k.seat_commitment), 0) AS seats, "
        "COALESCE(SUM(k.service_hours), 0) AS service_hours, COUNT(k.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM contract WHERE status IN ('active','expiring')), 1) AS "
        "share_bp FROM bands b LEFT JOIN contract k ON k.status IN ('active','expiring') "
        "AND (unixepoch(k.ends_on) - unixepoch(k.starts_on)) / 86400 BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("contracts", 2),
)

report(
    "contract_elapsed_bands",
    "clients",
    "Live contracts by elapsed share of term band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('not_started', -100000, -1), ('0-25', 0, 25), "
        "('26-50', 26, 50), ('51-75', 51, 75), ('76-100', 76, 100), "
        "('past_end', 101, 100000)) SELECT b.band AS band, COUNT(k.id) AS contracts, "
        "COALESCE(SUM(k.seat_commitment), 0) AS seats, COALESCE(SUM(k.service_hours), 0) AS "
        "service_hours, COUNT(k.id) * 10000 / MAX((SELECT COUNT(*) FROM contract WHERE status "
        "IN ('active','expiring')), 1) AS share_bp FROM bands b LEFT JOIN contract k ON "
        "k.status IN ('active','expiring') AND (unixepoch(:as_of) - unixepoch(k.starts_on)) "
        "* 100 / MAX((unixepoch(k.ends_on) - unixepoch(k.starts_on)) / 86400, 1) / 86400 "
        "BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("contracts", 2),
)

report(
    "contract_end_horizon_counts",
    "clients",
    "Live contracts by days-to-end horizon band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('past_end', -100000, -1), ('0-30', 0, 30), "
        "('31-90', 31, 90), ('91-180', 91, 180), ('181+', 181, 100000)) SELECT b.band AS "
        "band, COUNT(k.id) AS contracts, COUNT(DISTINCT k.client) AS clients, "
        "COALESCE(SUM(k.seat_commitment), 0) AS seats, COALESCE(SUM(k.service_hours), 0) AS "
        "service_hours, COUNT(k.id) * 10000 / MAX((SELECT COUNT(*) FROM contract WHERE status "
        "IN ('active','expiring')), 1) AS share_bp, COALESCE(SUM(k.status = 'expiring' OR "
        "k.ends_on < :as_of), 0) AS urgent_contracts FROM bands b LEFT JOIN contract k ON "
        "k.status IN ('active','expiring') AND (unixepoch(k.ends_on) - unixepoch(:as_of)) "
        "/ 86400 BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("urgent_contracts", 0),
)

report(
    "rate_card_freshness_bands",
    "clients",
    "Active rate cards by age since effective band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-90', -100000, 90), ('91-180', 91, 180), "
        "('181-365', 181, 365), ('366+', 366, 100000)) SELECT b.band AS band, COUNT(r.id) AS "
        "cards, COUNT(DISTINCT r.contract) AS contracts, COUNT(DISTINCT k.client) AS clients, "
        "COALESCE(MAX(r.after_hours_uplift), 0) AS max_uplift_pct, COUNT(r.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM rate_card WHERE status = 'active'), 1) AS share_bp FROM "
        "bands b LEFT JOIN rate_card r ON r.status = 'active' AND (unixepoch(:as_of) - "
        "unixepoch(r.effective_from)) / 86400 BETWEEN b.lo AND b.hi LEFT JOIN contract k ON "
        "k.id = r.contract GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("share_bp", 5000),
)

report(
    "client_mix_by_industry",
    "clients",
    "Client and live commitment mix by industry",
    (
        "WITH live AS (SELECT client, COUNT(*) AS contracts, SUM(seat_commitment) AS seats, "
        "SUM(service_hours) AS hours FROM contract WHERE status IN ('active','expiring') "
        "GROUP BY client) SELECT c.industry AS industry, COUNT(*) AS clients, "
        "SUM(c.status = 'active') AS active_clients, SUM(c.status = 'prospect') AS prospects, "
        "SUM(c.status = 'suspended') AS suspended_clients, SUM(c.status = 'churned') AS "
        "churned_clients, COALESCE(SUM(l.contracts), 0) AS live_contracts, "
        "COALESCE(SUM(l.seats), 0) AS seats, COALESCE(SUM(l.hours), 0) AS service_hours, "
        "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM client), 1) AS client_share_bp, "
        "SUM(c.status = 'active') * 10000 / COUNT(*) AS active_bp FROM client c LEFT JOIN "
        "live l ON l.client = c.id GROUP BY c.industry ORDER BY seats DESC, industry"
    ),
    alert=("suspended_clients", 0),
)

report(
    "client_mix_by_country",
    "clients",
    "Client, manager coverage, and live seats by country",
    (
        "WITH live AS (SELECT client, COUNT(*) AS contracts, SUM(seat_commitment) AS seats, "
        "SUM(service_hours) AS hours FROM contract WHERE status IN ('active','expiring') "
        "GROUP BY client) SELECT c.country AS country, COUNT(*) AS clients, "
        "SUM(c.status = 'active') AS active_clients, SUM(c.status = 'prospect') AS prospects, "
        "SUM(c.status = 'suspended') AS suspended_clients, SUM(c.status = 'churned') AS "
        "churned_clients, COALESCE(SUM(l.contracts), 0) AS live_contracts, "
        "COALESCE(SUM(l.seats), 0) AS seats, COALESCE(SUM(l.hours), 0) AS service_hours, "
        "COUNT(DISTINCT c.account_manager) AS managers, SUM(c.account_manager IS NULL) AS "
        "unassigned_clients, COALESCE(SUM(l.seats), 0) * 10000 / MAX((SELECT "
        "SUM(seat_commitment) FROM contract WHERE status IN ('active','expiring')), 1) AS "
        "seat_share_bp FROM client c LEFT JOIN live l ON l.client = c.id GROUP BY c.country "
        "ORDER BY seats DESC, country"
    ),
    alert=("unassigned_clients", 0),
)

report(
    "contract_pipeline_by_status",
    "clients",
    "Contract pipeline counts and commitments by status",
    (
        "SELECT status, COUNT(*) AS contracts, COUNT(DISTINCT client) AS clients, "
        "SUM(seat_commitment) AS seats, SUM(service_hours) AS service_hours, COUNT(*) * 10000 "
        "/ MAX((SELECT COUNT(*) FROM contract), 1) AS share_bp, SUM(seat_commitment) * 100 / "
        "COUNT(*) AS avg_seats_x100, SUM(service_hours) * 100 / SUM(seat_commitment) AS "
        "hours_per_seat_x100, MIN(starts_on) AS earliest_start, MAX(ends_on) AS latest_end, "
        "SUM((unixepoch(ends_on) - unixepoch(starts_on)) / 86400) / COUNT(*) AS avg_term_days "
        "FROM contract GROUP BY status ORDER BY CASE status WHEN 'draft' THEN 0 WHEN 'active' "
        "THEN 1 WHEN 'expiring' THEN 2 ELSE 3 END"
    ),
    alert=("contracts", 4),
)

report(
    "draft_contract_pipeline_by_client",
    "clients",
    "Draft contract pipeline waiting to start by client",
    (
        "SELECT c.name AS client, c.status AS client_status, "
        "COALESCE(c.account_manager, 'unassigned') AS manager, COUNT(*) AS draft_contracts, "
        "SUM(k.seat_commitment) AS seats, SUM(k.service_hours) AS service_hours, "
        "MIN(k.starts_on) AS next_start, MAX(k.ends_on) AS latest_end, "
        "SUM(k.seat_commitment) * 10000 / MAX((SELECT SUM(seat_commitment) FROM contract "
        "WHERE status = 'draft'), 1) AS draft_seat_share_bp, CASE WHEN c.status = 'active' "
        "THEN 'expansion' WHEN c.status = 'prospect' THEN 'onboarding' WHEN c.status = "
        "'suspended' THEN 'blocked_suspended' ELSE 'blocked_churned' END AS readiness "
        "FROM contract k JOIN client c ON c.id = k.client WHERE k.status = 'draft' "
        "GROUP BY c.name, c.status, manager ORDER BY seats DESC, client"
    ),
    alert=("seats", 25),
)
