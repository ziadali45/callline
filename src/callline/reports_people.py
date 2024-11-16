"""Report declarations: people."""

from callline.reports_engine import report

report(
    "agents_by_status",
    "people",
    "Agents by status",
    ("SELECT status, COUNT(*) AS agents FROM agent GROUP BY status ORDER BY status "),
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

