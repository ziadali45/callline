"""People review reports: team load, skill currency, roster cover.

Counts use correlated subqueries per agent or team so membership,
skill, and roster totals cannot fan out against each other.
"""

from callline.reports_engine import report

report(
    "team_capacity_review",
    "people",
    "Active membership against team capacity",
    (
        "SELECT t.code AS team, t.name AS name, t.status AS status, t.max_size AS "
        "max_size, (SELECT COUNT(*) FROM team_member m WHERE m.team = t.id AND "
        "m.status = 'active') AS active_members, t.max_size - (SELECT COUNT(*) FROM "
        "team_member m WHERE m.team = t.id AND m.status = 'active') AS open_seats, "
        "(SELECT COUNT(*) FROM team_member m WHERE m.team = t.id AND m.status = "
        "'active' AND m.role = 'team_lead') AS leads, (SELECT COUNT(*) FROM "
        "team_member m WHERE m.team = t.id AND m.status = 'left') AS departed FROM "
        "team t ORDER BY t.code"
    ),
)

report(
    "agent_skill_currency_review",
    "people",
    "Skill currency per agent at the as-of date",
    (
        "SELECT a.code AS agent, a.name AS name, a.status AS status, (SELECT COUNT(*) "
        "FROM agent_skill s WHERE s.agent = a.id AND s.status = 'active') AS "
        "active_skills, (SELECT COUNT(*) FROM agent_skill s WHERE s.agent = a.id AND "
        "s.status = 'active' AND s.expires_on IS NOT NULL AND s.expires_on < :as_of) "
        "AS lapsed_active, (SELECT COUNT(*) FROM agent_skill s WHERE s.agent = a.id "
        "AND s.status = 'active' AND s.expires_on BETWEEN :as_of AND date(:as_of, "
        "'+30 days')) AS expiring_30d, (SELECT COALESCE(MAX(s.level), 0) FROM "
        "agent_skill s WHERE s.agent = a.id AND s.status = 'active') AS highest_level "
        "FROM agent a ORDER BY a.code"
    ),
    alert=("lapsed_active", 0),
)

report(
    "roster_cover_review",
    "people",
    "Roster cover by work date and queue",
    (
        "SELECT r.work_date AS work_date, q.code AS queue, COUNT(*) AS entries, "
        "SUM(r.status = 'published') AS published, SUM(r.status = 'planned') AS "
        "planned, SUM(r.status = 'absent') AS absent, COUNT(DISTINCT r.agent) AS "
        "agents, COUNT(DISTINCT r.pattern) AS patterns FROM roster_entry r LEFT JOIN "
        "queue q ON q.id = r.queue WHERE r.work_date >= :as_of GROUP BY r.work_date, "
        "q.code ORDER BY r.work_date, q.code"
    ),
)

report(
    "agent_tenure_band_review",
    "people",
    "Agent tenure bands at the as-of date",
    (
        "SELECT CASE WHEN (unixepoch(:as_of) - unixepoch(hired_on)) / 86400 < 90 THEN "
        "'under_90d' WHEN (unixepoch(:as_of) - unixepoch(hired_on)) / 86400 < 365 "
        "THEN '90d_1y' WHEN (unixepoch(:as_of) - unixepoch(hired_on)) / 86400 < 1095 "
        "THEN '1y_3y' ELSE '3y_plus' END AS band, COUNT(*) AS agents, SUM(status = "
        "'active') AS active_agents, SUM(employment = 'full_time') AS full_time, "
        "MIN(hired_on) AS earliest_hire FROM agent WHERE status <> 'exited' GROUP BY "
        "band ORDER BY earliest_hire"
    ),
)

report(
    "shift_pattern_load_review",
    "people",
    "Roster load per shift pattern",
    (
        "SELECT p.code AS pattern, p.name AS name, p.status AS status, "
        "p.break_minutes AS break_minutes, (SELECT COUNT(*) FROM roster_entry r WHERE "
        "r.pattern = p.id) AS entries, (SELECT COUNT(DISTINCT r.agent) FROM "
        "roster_entry r WHERE r.pattern = p.id) AS agents, (SELECT COUNT(*) FROM "
        "roster_entry r WHERE r.pattern = p.id AND r.status = 'worked') AS worked, "
        "(SELECT COUNT(*) FROM roster_entry r WHERE r.pattern = p.id AND r.status = "
        "'absent') AS absent FROM shift_pattern p ORDER BY p.code"
    ),
)

report(
    "team_role_mix_review",
    "people",
    "Active team role mix",
    (
        "SELECT t.code AS team, m.role AS role, COUNT(*) AS members, MIN(m.joined_on) "
        "AS earliest_join, MAX(m.joined_on) AS latest_join FROM team_member m JOIN "
        "team t ON t.id = m.team WHERE m.status = 'active' GROUP BY t.id, m.role "
        "ORDER BY t.code, m.role"
    ),
)

report(
    "agent_language_coverage_review",
    "people",
    "Agent language coverage by employment type",
    (
        "SELECT employment, COUNT(*) AS agents, SUM(status = 'active') AS "
        "active_agents, SUM(languages LIKE '%spanish%') AS spanish, SUM(languages "
        "LIKE '%french%') AS french, SUM(languages LIKE '%arabic%') AS arabic, "
        "SUM(site IS NULL) AS without_site FROM agent WHERE status <> 'exited' GROUP "
        "BY employment ORDER BY employment"
    ),
)

report(
    "roster_agent_load_review",
    "people",
    "Upcoming roster load per agent",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COUNT(*) FROM roster_entry r "
        "WHERE r.agent = a.id AND r.work_date >= :as_of AND r.status IN "
        "('planned','published')) AS upcoming_entries, (SELECT COUNT(DISTINCT "
        "r.work_date) FROM roster_entry r WHERE r.agent = a.id AND r.work_date >= "
        ":as_of AND r.status IN ('planned','published')) AS upcoming_days, (SELECT "
        "MIN(r.work_date) FROM roster_entry r WHERE r.agent = a.id AND r.work_date >= "
        ":as_of AND r.status IN ('planned','published')) AS next_shift, (SELECT "
        "COUNT(*) FROM roster_entry r WHERE r.agent = a.id AND r.status = 'absent') "
        "AS absences FROM agent a WHERE a.status = 'active' ORDER BY upcoming_entries "
        "DESC, a.code"
    ),
)
