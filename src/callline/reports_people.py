"""Report declarations: people."""

from callline.reports_engine import report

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

