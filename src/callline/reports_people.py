"""Report declarations: people."""

from callline.reports_engine import report

report(
    "agents_by_status",
    "people",
    "Agent count per status",
    "SELECT status, COUNT(*) AS agents FROM agent GROUP BY status ORDER BY status",
)

report(
    "agents_without_team",
    "people",
    "Active agents not assigned to any team",
    (
        "SELECT code, name FROM agent WHERE status = 'active' AND "
        "id NOT IN (SELECT agent FROM team_member WHERE status = 'active') "
        "ORDER BY code"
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
