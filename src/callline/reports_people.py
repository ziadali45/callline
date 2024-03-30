"""Report declarations: people."""

from callline.reports_engine import report

report(
    "agents_by_status",
    "people",
    "Agents by status",
    ("SELECT status, COUNT(*) AS agents FROM agent GROUP BY status ORDER BY status "),
)

report(
    "team_sizes",
    "people",
    "Team sizes against capacity",
    (
        "SELECT t.name AS team, t.max_size, COUNT(m.id) AS members FROM team t LEFT "
        "JOIN team_member m ON m.team = t.id AND m.status = 'active' GROUP BY "
        "t.name, t.max_size ORDER BY members DESC "
    ),
    alert=("members", 0),
)

report(
    "agent_skill_levels",
    "people",
    "Average skill level by skill",
    (
        "SELECT s.name AS skill, COUNT(a.id) AS agents, AVG(a.level) AS avg_level "
        "FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id AND a.status = "
        "'active' GROUP BY s.name ORDER BY agents DESC "
    ),
)

report(
    "skills_expiring",
    "people",
    "Agent skills expiring by a date",
    (
        "SELECT ag.name AS agent, s.name AS skill, a.expires_on FROM agent_skill a "
        "JOIN agent ag ON ag.id = a.agent JOIN skill s ON s.id = a.skill WHERE "
        "a.status = 'active' AND a.expires_on IS NOT NULL AND a.expires_on <= "
        ":until ORDER BY a.expires_on "
    ),
)

report(
    "roster_by_queue",
    "people",
    "Roster entries by queue and status",
    (
        "SELECT q.name AS queue, r.status, COUNT(*) AS entries FROM roster_entry r "
        "JOIN queue q ON q.id = r.queue GROUP BY q.name, r.status ORDER BY q.name, "
        "r.status "
    ),
)

report(
    "agents_by_employment",
    "people",
    "Agents by employment type",
    (
        "SELECT employment, COUNT(*) AS agents FROM agent WHERE status = 'active' "
        "GROUP BY employment ORDER BY employment "
    ),
)

report(
    "shift_patterns_in_use",
    "people",
    "Shift patterns by roster volume",
    (
        "SELECT p.name AS pattern, COUNT(r.id) AS roster_entries FROM shift_pattern "
        "p LEFT JOIN roster_entry r ON r.pattern = p.id GROUP BY p.name ORDER BY "
        "roster_entries DESC "
    ),
)

report(
    "agents_without_team",
    "people",
    "Active agents without a team",
    (
        "SELECT a.code, a.name FROM agent a WHERE a.status = 'active' AND NOT "
        "EXISTS (SELECT 1 FROM team_member m WHERE m.agent = a.id AND m.status = "
        "'active') ORDER BY a.name "
    ),
)

report(
    "agents_by_team",
    "people",
    "Active team members by team",
    (
        "SELECT t.name AS team, COUNT(*) AS members FROM team_member m JOIN team t "
        "ON t.id = m.team WHERE m.status = 'active' GROUP BY t.name ORDER BY "
        "members DESC "
    ),
)

report(
    "certified_skills_by_agent",
    "people",
    "Certified skills per agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS skills, MAX(s.level) AS top_level FROM "
        "agent_skill s JOIN agent a ON a.id = s.agent WHERE s.status = 'active' "
        "GROUP BY a.name ORDER BY skills DESC "
    ),
)
