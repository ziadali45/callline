"""Report declarations: people depth views.

Second-order people views: employment site mix, team location
load, member role mix, skill level load, pattern break load,
roster queue load, agent skill depth, and team roster depth.
Shares are basis points.
"""

from callline.reports_engine import report

report(
    "agent_employment_site_mix",
    "people",
    "Agents by employment and site",
    (
        "SELECT a.employment AS employment, COALESCE(s.name, 'remote') AS site, "
        "COUNT(*) AS agents, SUM(a.status = 'active') AS active, "
        "SUM(a.status = 'training') AS training FROM agent a "
        "LEFT JOIN site s ON s.id = a.site GROUP BY a.employment, site "
        "ORDER BY a.employment, site"
    ),
)
report(
    "team_site_load_view",
    "people",
    "Teams by location",
    (
        "SELECT location, COUNT(*) AS teams, SUM(status = 'active') AS active, "
        "SUM(max_size) AS max_size, COUNT(DISTINCT queue) AS queues "
        "FROM team GROUP BY location ORDER BY location"
    ),
)
report(
    "team_member_role_mix",
    "people",
    "Team members by role",
    (
        "SELECT role, COUNT(*) AS members, SUM(status = 'active') AS active, "
        "SUM(status = 'left') AS left_members, COUNT(DISTINCT team) AS teams, "
        "COUNT(DISTINCT agent) AS agents FROM team_member GROUP BY role ORDER BY role"
    ),
)
report(
    "agent_skill_level_load",
    "people",
    "Agent skills by level",
    (
        "SELECT level, COUNT(*) AS skills, SUM(status = 'active') AS active, "
        "SUM(status = 'expired') AS expired, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT skill) AS distinct_skills FROM agent_skill "
        "GROUP BY level ORDER BY level"
    ),
    alert=("expired", 2),
)
report(
    "pattern_break_mix_view",
    "people",
    "Shift patterns by break",
    (
        "SELECT break_minutes, COUNT(*) AS patterns, SUM(status = 'active') AS active, "
        "COUNT(DISTINCT days) AS day_shapes FROM shift_pattern "
        "GROUP BY break_minutes ORDER BY break_minutes"
    ),
)
report(
    "roster_queue_load",
    "people",
    "Roster entries by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS entries, SUM(r.status = 'published') AS published, "
        "SUM(r.status = 'worked') AS worked, SUM(r.status = 'absent') AS absent, "
        "COUNT(DISTINCT r.agent) AS agents FROM roster_entry r "
        "JOIN queue q ON q.id = r.queue GROUP BY q.name ORDER BY q.name"
    ),
    alert=("absent", 2),
)
report(
    "agent_skill_depth_view",
    "people",
    "Skill depth by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS skills, SUM(s.level) AS total_level, "
        "MAX(s.level) AS max_level, SUM(s.status = 'active') AS active "
        "FROM agent_skill s JOIN agent a ON a.id = s.agent "
        "GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "team_roster_depth",
    "people",
    "Roster depth by team",
    (
        "SELECT t.name AS team, t.max_size AS max_size, "
        "(SELECT COUNT(*) FROM team_member m WHERE m.team = t.id AND m.status = 'active') "
        "AS active_members, "
        "(SELECT COUNT(*) FROM roster_entry r JOIN team_member m ON m.agent = r.agent "
        "WHERE m.team = t.id AND m.status = 'active') AS roster_entries "
        "FROM team t ORDER BY t.name"
    ),
)
