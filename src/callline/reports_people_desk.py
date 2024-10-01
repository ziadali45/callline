"""People-desk reports: team capacity, skill depth, and language cover.

Ages are whole days from ``unixepoch`` differences divided by 86400 and
ratios are integer basis points (multiplication before division), so
every figure is exact; ``:as_of`` is caller-supplied. An expert holds an
active skill at level 4 or 5. Language cover reads the comma-separated
codes on each agent, matched whole so ``en`` never matches inside a
longer code.
"""

from callline.reports_engine import report

report(
    "team_capacity_headroom_by_team",
    "people",
    "Team capacity headroom and utilisation",
    (
        "SELECT t.name AS team, t.status, t.max_size, COUNT(m.id) AS members, "
        "t.max_size - COUNT(m.id) AS headroom, COUNT(m.id) * 10000 / MAX(t.max_size, 1) "
        "AS utilisation_bp, COALESCE(SUM(m.role = 'team_lead'), 0) AS leads, "
        "COALESCE(SUM(m.role IN ('senior','team_lead')), 0) AS senior_plus, "
        "COALESCE(SUM(m.role = 'qa'), 0) AS qa FROM team t LEFT JOIN team_member m "
        "ON m.team = t.id AND m.status = 'active' GROUP BY t.id, t.name, t.status, "
        "t.max_size ORDER BY utilisation_bp DESC, team"
    ),
    alert=("utilisation_bp", 8999),
)

report(
    "team_role_mix_by_team",
    "people",
    "Active team role mix and lead span",
    (
        "SELECT t.name AS team, COUNT(m.id) AS members, COALESCE(SUM(m.role = 'agent'), 0) "
        "AS agents, COALESCE(SUM(m.role = 'senior'), 0) AS seniors, "
        "COALESCE(SUM(m.role = 'team_lead'), 0) AS leads, COALESCE(SUM(m.role = 'qa'), 0) "
        "AS qa, COALESCE(SUM(m.role = 'team_lead'), 0) * 10000 / MAX(COUNT(m.id), 1) "
        "AS lead_bp, COALESCE(SUM(m.role IN ('senior','team_lead')), 0) * 10000 / "
        "MAX(COUNT(m.id), 1) AS senior_plus_bp, COUNT(m.id) * 10 / "
        "MAX(COALESCE(SUM(m.role = 'team_lead'), 0), 1) AS members_per_lead_x10 "
        "FROM team t LEFT JOIN team_member m ON m.team = t.id AND m.status = 'active' "
        "GROUP BY t.id, t.name ORDER BY members_per_lead_x10 DESC, team"
    ),
    alert=("members_per_lead_x10", 100),
)

report(
    "team_membership_tenure_bands",
    "people",
    "Active team membership by tenure band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-89', -100000, 89), ('90-364', 90, 364), "
        "('365-729', 365, 729), ('730+', 730, 100000)) SELECT b.band AS band, COUNT(m.id) AS "
        "members, COUNT(DISTINCT m.team) AS teams, COUNT(DISTINCT m.agent) AS agents, "
        "COALESCE(SUM(m.role = 'team_lead'), 0) AS leads, COUNT(m.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM team_member WHERE status = 'active'), 1) AS share_bp "
        "FROM bands b LEFT JOIN team_member m ON m.status = 'active' AND "
        "(unixepoch(:as_of) - unixepoch(m.joined_on)) / 86400 BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("share_bp", 6000),
)

report(
    "team_churn_by_team",
    "people",
    "Team membership churn and active tenure",
    (
        "SELECT t.name AS team, t.status, COALESCE(SUM(m.status = 'active'), 0) AS active, "
        "COALESCE(SUM(m.status = 'left'), 0) AS left_members, COUNT(m.id) AS total, "
        "COALESCE(SUM(m.status = 'left'), 0) * 10000 / MAX(COUNT(m.id), 1) AS left_bp, "
        "COALESCE(SUM(CASE WHEN m.status = 'active' THEN (unixepoch(:as_of) - "
        "unixepoch(m.joined_on)) / 86400 END), 0) * 10 / MAX(SUM(m.status = 'active'), 1) "
        "AS avg_active_days_x10, COALESCE(MAX(CASE WHEN m.status = 'active' THEN "
        "(unixepoch(:as_of) - unixepoch(m.joined_on)) / 86400 END), 0) AS oldest_active_days "
        "FROM team t LEFT JOIN team_member m ON m.team = t.id GROUP BY t.id, t.name, t.status "
        "ORDER BY left_bp DESC, team"
    ),
    alert=("left_bp", 3333),
)
