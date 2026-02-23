"""People second review reports: employment, skill, and roster views.

Expiry horizons compare certification dates with the caller as-of
date; membership counts stay exact through grouped joins.
"""

from callline.reports_engine import report

report(
    "agent_employment_review",
    "people",
    "Agents by employment type",
    (
        "SELECT employment, COUNT(*) AS agents, SUM(status = 'active') AS "
        "active_agents, SUM(status = 'training') AS training_agents, MIN(hired_on) AS "
        "earliest_hire FROM agent GROUP BY employment ORDER BY employment"
    ),
)

report(
    "team_location_capacity_review",
    "people",
    "Team capacity by location",
    (
        "SELECT location, COUNT(*) AS teams, SUM(status = 'active') AS active_teams, "
        "SUM(max_size) AS total_capacity, SUM(max_size) / COUNT(*) AS avg_capacity "
        "FROM team GROUP BY location ORDER BY location"
    ),
)

report(
    "agent_skill_level_review",
    "people",
    "Agent skills by level with expiry horizon",
    (
        "SELECT level, COUNT(*) AS certifications, COUNT(DISTINCT agent) AS agents, "
        "SUM(status = 'active') AS active, SUM(expires_on IS NOT NULL AND expires_on "
        "< :as_of) AS expired_by_as_of, MIN(certified_on) AS first_certified FROM "
        "agent_skill GROUP BY level ORDER BY level"
    ),
    alert=("expired_by_as_of", 0),
)

report(
    "shift_pattern_break_review",
    "people",
    "Shift patterns by working days",
    (
        "SELECT days, COUNT(*) AS patterns, SUM(status = 'active') AS "
        "active_patterns, SUM(break_minutes) AS total_break_minutes, "
        "SUM(break_minutes) / COUNT(*) AS avg_break_minutes FROM shift_pattern GROUP "
        "BY days ORDER BY days"
    ),
)

report(
    "roster_status_mix_review",
    "people",
    "Roster entries by status",
    (
        "SELECT status, COUNT(*) AS entries, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT queue) AS queues, MIN(work_date) AS first_date, "
        "MAX(work_date) AS last_date FROM roster_entry GROUP BY status ORDER BY "
        "status"
    ),
)

report(
    "team_role_coverage_review",
    "people",
    "Team membership by role",
    (
        "SELECT role, COUNT(*) AS memberships, SUM(status = 'active') AS "
        "active_members, COUNT(DISTINCT team) AS teams, COUNT(DISTINCT agent) AS "
        "agents, MIN(joined_on) AS first_joined FROM team_member GROUP BY role ORDER "
        "BY role"
    ),
)
