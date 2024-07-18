"""Report declarations: billing ageing and exposure depth.

Ageing bands by client, band shares, days-past-due weighting, invoices
falling due inside a window, credit-headroom bands, fee per seat,
rate-card age, unapplied credit waiting time, and campaign budget
against billed revenue. Ages are integer days from
``unixepoch() / 86400`` against the bound ``:as_of`` parameter, ratios
are integer basis points by cross-multiplication, and money is
integer cents throughout.
"""

from callline.reports_engine import report

report(
    "billing_ageing_by_client",
    "clients",
    "Outstanding invoice ageing bands by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, SUM(i.total) AS total_cents, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 <= 0 "
        "THEN i.total ELSE 0 END) AS current_cents, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 "
        "BETWEEN 1 AND 30 THEN i.total ELSE 0 END) AS aged_1_30_cents, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 "
        "BETWEEN 31 AND 60 THEN i.total ELSE 0 END) AS aged_31_60_cents, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 "
        "BETWEEN 61 AND 90 THEN i.total ELSE 0 END) AS aged_61_90_cents, "
        "SUM(CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 > 90 "
        "THEN i.total ELSE 0 END) AS aged_90_plus_cents "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client WHERE i.status IN ('issued', 'overdue') "
        "GROUP BY c.name ORDER BY aged_90_plus_cents DESC, c.name"
    ),
    alert=("aged_90_plus_cents", 0),
)

report(
    "billing_ageing_band_shares",
    "clients",
    "Outstanding ageing band shares across clients",
    (
        "SELECT CASE WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 <= 0 "
        "THEN 'current' WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 <= 30 "
        "THEN '1-30' WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 <= 60 "
        "THEN '31-60' WHEN (unixepoch(:as_of) - unixepoch(i.due_on)) / 86400 <= 90 "
        "THEN '61-90' ELSE '90+' END AS band, COUNT(*) AS invoices, "
        "COUNT(DISTINCT k.client) AS clients, SUM(i.total) AS total_cents, "
        "(SUM(i.total) * 10000) / (SELECT SUM(total) FROM client_invoice "
        "WHERE status IN ('issued', 'overdue')) AS share_bp, "
        "MIN(i.due_on) AS oldest_due_on FROM client_invoice i "
        "JOIN contract k ON k.id = i.contract "
        "WHERE i.status IN ('issued', 'overdue') GROUP BY band "
        "ORDER BY MAX(i.due_on) DESC"
    ),
    alert=("share_bp", 5000),
)

report(
    "billing_days_past_due_by_client",
    "clients",
    "Days past due weighting by client",
    (
        "SELECT c.name AS client, COUNT(*) AS overdue_invoices, "
        "SUM(i.total) AS overdue_cents, "
        "MAX((unixepoch(:as_of) - unixepoch(i.due_on)) / 86400) AS max_days, "
        "SUM((unixepoch(:as_of) - unixepoch(i.due_on)) / 86400) / COUNT(*) "
        "AS avg_days, "
        "SUM(i.total * ((unixepoch(:as_of) - unixepoch(i.due_on)) / 86400)) "
        "/ SUM(i.total) AS weighted_days "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client WHERE i.status = 'overdue' "
        "GROUP BY c.name ORDER BY weighted_days DESC, c.name"
    ),
    alert=("max_days", 60),
)

report(
    "billing_due_within_window_by_client",
    "clients",
    "Issued invoices falling due within a window by client",
    (
        "SELECT c.name AS client, COUNT(*) AS invoices, SUM(i.total) AS due_cents, "
        "SUM(CASE WHEN i.due_on = :as_of THEN i.total ELSE 0 END) AS due_today_cents, "
        "MIN(i.due_on) AS next_due_on, "
        "MIN((unixepoch(i.due_on) - unixepoch(:as_of)) / 86400) AS days_to_next_due "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "JOIN client c ON c.id = k.client WHERE i.status = 'issued' "
        "AND (unixepoch(i.due_on) - unixepoch(:as_of)) / 86400 "
        "BETWEEN 0 AND :within_days GROUP BY c.name "
        "ORDER BY due_cents DESC, c.name"
    ),
    alert=("due_cents", 500000),
)

report(
    "billing_credit_headroom_bands",
    "clients",
    "Clients banded by credit headroom utilisation",
    (
        "SELECT CASE WHEN u.limit_cents = 0 THEN 'no_limit' "
        "WHEN u.outstanding_cents * 2 < u.limit_cents THEN 'under_50' "
        "WHEN u.outstanding_cents * 10 < u.limit_cents * 8 THEN '50_to_80' "
        "WHEN u.outstanding_cents <= u.limit_cents THEN '80_to_100' "
        "ELSE 'over_limit' END AS band, COUNT(*) AS clients, "
        "SUM(u.limit_cents) AS limit_cents, "
        "SUM(u.outstanding_cents) AS outstanding_cents, "
        "SUM(u.limit_cents - u.outstanding_cents) AS headroom_cents FROM ("
        "SELECT c.id AS client_id, c.credit_limit AS limit_cents, "
        "COALESCE(SUM(i.total), 0) AS outstanding_cents FROM client c "
        "LEFT JOIN contract k ON k.client = c.id "
        "LEFT JOIN client_invoice i ON i.contract = k.id "
        "AND i.status IN ('issued', 'overdue') GROUP BY c.id, c.credit_limit"
        ") u GROUP BY band ORDER BY MIN(u.limit_cents - u.outstanding_cents)"
    ),
    alert=("outstanding_cents", 1000000),
)

report(
    "billing_contract_fee_per_seat",
    "clients",
    "Monthly fee per committed seat and service hour",
    (
        "SELECT k.name AS contract, c.name AS client, "
        "k.monthly_fee AS monthly_fee_cents, k.seat_commitment AS seats, "
        "k.service_hours AS service_hours, "
        "CASE WHEN k.seat_commitment > 0 THEN k.monthly_fee / k.seat_commitment "
        "ELSE 0 END AS fee_per_seat_cents, "
        "CASE WHEN k.service_hours > 0 THEN k.monthly_fee / k.service_hours "
        "ELSE 0 END AS fee_per_hour_cents "
        "FROM contract k JOIN client c ON c.id = k.client "
        "WHERE k.status IN ('active', 'expiring') "
        "ORDER BY fee_per_seat_cents DESC, k.name"
    ),
    alert=("fee_per_seat_cents", 10000),
)

report(
    "billing_rate_card_age_by_contract",
    "clients",
    "Rate card age and supersession by contract",
    (
        "SELECT k.name AS contract, c.name AS client, "
        "SUM(CASE WHEN r.status = 'active' THEN 1 ELSE 0 END) AS active_cards, "
        "SUM(CASE WHEN r.status = 'superseded' THEN 1 ELSE 0 END) AS superseded_cards, "
        "SUM(CASE WHEN r.status = 'draft' THEN 1 ELSE 0 END) AS draft_cards, "
        "MAX(CASE WHEN r.status = 'active' THEN r.effective_from END) "
        "AS latest_active_from, "
        "(unixepoch(:as_of) - unixepoch(MAX(CASE WHEN r.status = 'active' "
        "THEN r.effective_from END))) / 86400 AS days_since_latest "
        "FROM rate_card r "
        "JOIN contract k ON k.id = r.contract JOIN client c ON c.id = k.client "
        "GROUP BY k.name, c.name ORDER BY days_since_latest DESC, k.name"
    ),
    alert=("days_since_latest", 365),
)

report(
    "billing_unapplied_credit_by_client",
    "clients",
    "Issued credit notes waiting to be applied by client",
    (
        "SELECT c.name AS client, COUNT(*) AS notes, SUM(n.amount) AS amount_cents, "
        "MIN(n.issued_on) AS oldest_issued_on, "
        "MAX((unixepoch(:as_of) - unixepoch(n.issued_on)) / 86400) AS max_wait_days, "
        "SUM(n.amount * ((unixepoch(:as_of) - unixepoch(n.issued_on)) / 86400)) "
        "/ SUM(n.amount) AS weighted_wait_days "
        "FROM credit_note n JOIN client_invoice i ON i.id = n.invoice "
        "JOIN contract k ON k.id = i.contract JOIN client c ON c.id = k.client "
        "WHERE n.status = 'issued' GROUP BY c.name "
        "ORDER BY max_wait_days DESC, c.name"
    ),
    alert=("max_wait_days", 30),
)

report(
    "billing_campaign_budget_vs_billed",
    "clients",
    "Active campaign budget against billed revenue by client",
    (
        "SELECT c.name AS client, COUNT(DISTINCT cp.id) AS active_campaigns, "
        "SUM(cp.budget) AS campaign_budget_cents, "
        "COALESCE(b.billed_cents, 0) AS billed_cents, "
        "CASE WHEN COALESCE(b.billed_cents, 0) > 0 THEN "
        "(SUM(cp.budget) * 10000) / b.billed_cents ELSE 0 END "
        "AS budget_to_billed_bp, SUM(cp.target_conversions) AS target_conversions "
        "FROM campaign cp JOIN client c ON c.id = cp.client LEFT JOIN ("
        "SELECT k.client AS client_id, SUM(i.total) AS billed_cents "
        "FROM client_invoice i JOIN contract k ON k.id = i.contract "
        "WHERE i.status IN ('issued', 'overdue', 'paid') GROUP BY k.client"
        ") b ON b.client_id = c.id WHERE cp.status = 'active' "
        "GROUP BY c.name, b.billed_cents "
        "ORDER BY campaign_budget_cents DESC, c.name"
    ),
    alert=("budget_to_billed_bp", 10000),
)
