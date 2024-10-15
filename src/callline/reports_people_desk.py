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
        "unixepoch(m.joined_on)) / 86400 END), 0) * 10 / "
        "MAX(COALESCE(SUM(m.status = 'active'), 0), 1) "
        "AS avg_active_days_x10, COALESCE(MAX(CASE WHEN m.status = 'active' THEN "
        "(unixepoch(:as_of) - unixepoch(m.joined_on)) / 86400 END), 0) AS oldest_active_days "
        "FROM team t LEFT JOIN team_member m ON m.team = t.id GROUP BY t.id, t.name, t.status "
        "ORDER BY left_bp DESC, team"
    ),
    alert=("left_bp", 3333),
)

report(
    "skill_depth_by_skill",
    "people",
    "Skill depth, expert share, and near expiry",
    (
        "SELECT s.name AS skill, s.category, COALESCE(SUM(a.status = 'active'), 0) AS certified, "
        "COALESCE(SUM(a.status = 'active' AND a.level >= 4), 0) AS experts, "
        "COALESCE(SUM(a.status = 'active' AND a.level <= 2), 0) AS novices, "
        "COALESCE(SUM(CASE WHEN a.status = 'active' THEN a.level END), 0) * 100 / "
        "MAX(COALESCE(SUM(a.status = 'active'), 0), 1) AS avg_level_x100, "
        "COALESCE(SUM(a.status = 'active' AND a.level >= 4), 0) * 10000 / "
        "MAX(COALESCE(SUM(a.status = 'active'), 0), 1) AS expert_bp, "
        "COALESCE(SUM(a.status = 'expired'), 0) "
        "AS expired, COALESCE(SUM(a.status = 'revoked'), 0) AS revoked, "
        "COALESCE(SUM(a.status = 'active' AND a.expires_on IS NOT NULL AND "
        "(unixepoch(a.expires_on) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 30), 0) "
        "AS expiring_30 FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id "
        "GROUP BY s.id, s.name, s.category ORDER BY expert_bp, skill"
    ),
    alert=("expiring_30", 0),
)

report(
    "skill_expert_shortage_by_skill",
    "people",
    "Skills below three active experts",
    (
        "WITH depth AS (SELECT s.id, s.name AS skill, COALESCE(SUM(a.status = 'active'), 0) "
        "AS certified, COALESCE(SUM(a.status = 'active' AND a.level >= 4), 0) AS experts, "
        "COALESCE(MAX(CASE WHEN a.status = 'active' THEN a.level END), 0) AS top_level "
        "FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id GROUP BY s.id, s.name), "
        "cover AS (SELECT a.skill, COUNT(DISTINCT m.team) AS expert_teams FROM agent_skill a "
        "JOIN team_member m ON m.agent = a.agent AND m.status = 'active' WHERE "
        "a.status = 'active' AND a.level >= 4 GROUP BY a.skill) SELECT d.skill, d.certified, "
        "d.experts, d.top_level, COALESCE(c.expert_teams, 0) AS expert_teams, "
        "MAX(3 - d.experts, 0) AS shortage FROM depth d LEFT JOIN cover c ON c.skill = d.id "
        "WHERE d.experts < 3 ORDER BY shortage DESC, d.skill"
    ),
    alert=("shortage", 0),
)

report(
    "team_skill_depth_by_team",
    "people",
    "Team skill depth across active members",
    (
        "SELECT t.name AS team, COUNT(DISTINCT m.id) AS members, "
        "COUNT(DISTINCT CASE WHEN a.id IS NOT NULL THEN m.agent END) AS skilled_members, "
        "COUNT(a.id) AS skill_rows, COUNT(DISTINCT a.skill) AS distinct_skills, "
        "COUNT(DISTINCT CASE WHEN a.level >= 4 THEN m.agent END) AS expert_members, "
        "COALESCE(SUM(a.level), 0) * 100 / MAX(COUNT(a.id), 1) AS avg_level_x100, "
        "COUNT(DISTINCT CASE WHEN a.id IS NOT NULL THEN m.agent END) * 10000 / "
        "MAX(COUNT(DISTINCT m.id), 1) AS skilled_bp, COUNT(DISTINCT m.id) - "
        "COUNT(DISTINCT CASE WHEN a.id IS NOT NULL THEN m.agent END) AS unskilled_members "
        "FROM team t LEFT JOIN team_member m ON m.team = t.id AND m.status = 'active' "
        "LEFT JOIN agent_skill a ON a.agent = m.agent AND a.status = 'active' "
        "GROUP BY t.id, t.name ORDER BY skilled_bp, team"
    ),
    alert=("unskilled_members", 0),
)

report(
    "agent_skill_breadth_bands",
    "people",
    "Active agents by certified skill breadth",
    (
        "WITH per_agent AS (SELECT ag.id, COUNT(a.id) AS skills, "
        "COALESCE(SUM(a.level >= 4), 0) AS expert_skills FROM agent ag LEFT JOIN "
        "agent_skill a ON a.agent = ag.id AND a.status = 'active' WHERE ag.status = 'active' "
        "GROUP BY ag.id), bands(band, lo, hi) AS (VALUES ('0', 0, 0), ('1', 1, 1), "
        "('2', 2, 2), ('3+', 3, 100000)) SELECT b.band AS band, COUNT(p.id) AS agents, "
        "COALESCE(SUM(p.expert_skills > 0), 0) AS expert_agents, COUNT(p.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM agent WHERE status = 'active'), 1) AS share_bp "
        "FROM bands b LEFT JOIN per_agent p ON p.skills BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("share_bp", 6000),
)

report(
    "skill_expiry_window_by_skill",
    "people",
    "Active skill expiry windows by skill",
    (
        "SELECT s.name AS skill, COALESCE(SUM(a.status = 'active'), 0) AS active, "
        "COALESCE(SUM(a.status = 'active' AND a.expires_on < :as_of), 0) AS overdue_active, "
        "COALESCE(SUM(a.status = 'active' AND (unixepoch(a.expires_on) - unixepoch(:as_of)) "
        "/ 86400 BETWEEN 0 AND 30), 0) AS due_0_30, COALESCE(SUM(a.status = 'active' AND "
        "(unixepoch(a.expires_on) - unixepoch(:as_of)) / 86400 BETWEEN 31 AND 90), 0) "
        "AS due_31_90, COALESCE(SUM(a.status = 'active' AND (unixepoch(a.expires_on) - "
        "unixepoch(:as_of)) / 86400 > 90), 0) AS due_after_90, "
        "COALESCE(SUM(a.status = 'active' AND a.expires_on IS NULL), 0) AS no_expiry, "
        "COALESCE(SUM(a.status = 'expired'), 0) AS expired_status, "
        "(COALESCE(SUM(a.status = 'active' AND a.expires_on < :as_of), 0) + "
        "COALESCE(SUM(a.status = 'active' AND (unixepoch(a.expires_on) - unixepoch(:as_of)) "
        "/ 86400 BETWEEN 0 AND 30), 0)) * 10000 / MAX(COALESCE(SUM(a.status = 'active'), 0), 1) "
        "AS at_risk_bp FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id "
        "GROUP BY s.id, s.name ORDER BY at_risk_bp DESC, skill"
    ),
    alert=("overdue_active", 0),
)

report(
    "language_coverage_by_language",
    "people",
    "Language coverage across active agents and teams",
    (
        "WITH langs(code) AS (VALUES ('en'), ('ar'), ('fr'), ('es'), ('de')) "
        "SELECT l.code AS language, COUNT(DISTINCT CASE WHEN ag.status = 'active' "
        "THEN ag.id END) AS speakers, COUNT(DISTINCT CASE WHEN ag.status = 'active' "
        "THEN ag.id END) * 10000 / MAX((SELECT COUNT(*) FROM agent WHERE status = 'active'), 1) "
        "AS share_bp, COUNT(DISTINCT CASE WHEN ag.status = 'active' THEN m.team END) "
        "AS teams_covered, COUNT(DISTINCT CASE WHEN ag.status = 'active' AND a.id IS NOT NULL "
        "THEN ag.id END) AS expert_speakers, COUNT(DISTINCT CASE WHEN ag.status = 'on_leave' "
        "THEN ag.id END) AS on_leave_speakers, (SELECT COUNT(*) FROM team t WHERE "
        "t.status = 'active' AND NOT EXISTS (SELECT 1 FROM team_member tm JOIN agent sa "
        "ON sa.id = tm.agent AND sa.status = 'active' WHERE tm.team = t.id AND "
        "tm.status = 'active' AND instr(',' || replace(lower(sa.languages), ' ', '') || ',', "
        "',' || l.code || ',') > 0)) AS uncovered_teams FROM langs l LEFT JOIN agent ag "
        "ON ag.status IN ('active','on_leave') AND instr(',' || "
        "replace(lower(ag.languages), ' ', '') || ',', ',' || l.code || ',') > 0 "
        "LEFT JOIN team_member m ON m.agent = ag.id AND m.status = 'active' "
        "LEFT JOIN agent_skill a ON a.agent = ag.id AND a.status = 'active' AND a.level >= 4 "
        "GROUP BY l.code ORDER BY share_bp, language"
    ),
    alert=("uncovered_teams", 0),
)
