"""Report declarations: people."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="agents_by_status",
        group="people",
        title="Agents by status",
        sql=("SELECT status, COUNT(*) AS agents FROM agent GROUP BY status ORDER BY status "),
    )
)

declare(
    ReportSpec(
        name="team_sizes",
        group="people",
        title="Team sizes against capacity",
        sql=(
            "SELECT t.name AS team, t.max_size, COUNT(m.id) AS members FROM team t "
            "LEFT JOIN team_member m ON m.team = t.id AND m.status = 'active' GROUP "
            "BY t.name, t.max_size ORDER BY members DESC "
        ),
        alert_column="members",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="agent_skill_levels",
        group="people",
        title="Average skill level by skill",
        sql=(
            "SELECT s.name AS skill, COUNT(a.id) AS agents, AVG(a.level) AS avg_level "
            "FROM skill s LEFT JOIN agent_skill a ON a.skill = s.id AND a.status = "
            "'active' GROUP BY s.name ORDER BY agents DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="skills_expiring",
        group="people",
        title="Agent skills expiring by a date",
        sql=(
            "SELECT ag.name AS agent, s.name AS skill, a.expires_on FROM agent_skill "
            "a JOIN agent ag ON ag.id = a.agent JOIN skill s ON s.id = a.skill WHERE "
            "a.status = 'active' AND a.expires_on IS NOT NULL AND a.expires_on <= "
            ":until ORDER BY a.expires_on "
        ),
    )
)

declare(
    ReportSpec(
        name="roster_by_queue",
        group="people",
        title="Roster entries by queue and status",
        sql=(
            "SELECT q.name AS queue, r.status, COUNT(*) AS entries FROM roster_entry "
            "r JOIN queue q ON q.id = r.queue GROUP BY q.name, r.status ORDER BY "
            "q.name, r.status "
        ),
    )
)

declare(
    ReportSpec(
        name="agents_by_employment",
        group="people",
        title="Agents by employment type",
        sql=(
            "SELECT employment, COUNT(*) AS agents FROM agent WHERE status = 'active' "
            "GROUP BY employment ORDER BY employment "
        ),
    )
)

declare(
    ReportSpec(
        name="shift_patterns_in_use",
        group="people",
        title="Shift patterns by roster volume",
        sql=(
            "SELECT p.name AS pattern, COUNT(r.id) AS roster_entries FROM "
            "shift_pattern p LEFT JOIN roster_entry r ON r.pattern = p.id GROUP BY "
            "p.name ORDER BY roster_entries DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="agents_without_team",
        group="people",
        title="Active agents without a team",
        sql=(
            "SELECT a.code, a.name FROM agent a WHERE a.status = 'active' AND NOT "
            "EXISTS (SELECT 1 FROM team_member m WHERE m.agent = a.id AND m.status = "
            "'active') ORDER BY a.name "
        ),
        alert_column="code",
    )
)

declare(
    ReportSpec(
        name="agents_by_team",
        group="people",
        title="Active team members by team",
        sql=(
            "SELECT t.name AS team, COUNT(*) AS members FROM team_member m JOIN "
            "team t ON t.id = m.team WHERE m.status = 'active' GROUP BY t.name "
            "ORDER BY members DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="certified_skills_by_agent",
        group="people",
        title="Certified skills per agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS skills, MAX(s.level) AS "
            "top_level FROM agent_skill s JOIN agent a ON a.id = s.agent WHERE "
            "s.status = 'active' GROUP BY a.name ORDER BY skills DESC "
        ),
    )
)
