"""Report declarations: people insight depth.

Second-order people views: site/employment mix, team location load,
skill certification windows, pattern break load, roster horizon, and
agent assignment depth. Shares are integer basis points; time views
take ``as_of`` as a bound parameter.
"""

from callline.reports_engine import report

report(
    "agent_site_employment_mix",
    "people",
    "Agents by site and employment type",
    (
        "SELECT COALESCE(s.name, 'no-site') AS site, a.employment AS employment, "
        "COUNT(*) AS agents, SUM(a.status = 'active') AS active_agents, "
        "SUM(a.status = 'training') AS training_agents, "
        "SUM(a.status = 'on_leave') AS on_leave_agents, "
        "SUM(a.status = 'exited') AS exited_agents, "
        "SUM(a.status = 'active') * 10000 / COUNT(*) AS active_bp "
        "FROM agent a LEFT JOIN site s ON s.id = a.site "
        "GROUP BY s.name, a.employment ORDER BY site, a.employment"
    ),
    alert=("on_leave_agents", 3),
)

report(
    "team_location_load",
    "people",
    "Teams and members by location",
    (
        "SELECT COALESCE(t.location, 'no-location') AS location, COUNT(DISTINCT t.id) AS teams, "
        "(SELECT COALESCE(SUM(t2.max_size),0) FROM team t2 WHERE "
        "t2.location IS t.location) AS capacity, COUNT(m.id) AS memberships, "
        "COALESCE(SUM(m.status = 'active'), 0) AS active_members, "
        "COALESCE(SUM(m.status = 'left'), 0) AS left_members, "
        "COUNT(DISTINCT CASE WHEN t.status = 'active' THEN t.id END) AS active_teams, "
        "COALESCE(SUM(m.status = 'active'), 0) * 10000 / MAX((SELECT "
        "COALESCE(SUM(t2.max_size),0) FROM team t2 WHERE t2.location IS t.location), 1) "
        "AS fill_bp FROM team t LEFT JOIN team_member m ON m.team = t.id "
        "GROUP BY t.location ORDER BY location"
    ),
    alert=("left_members", 3),
)

report(
    "agent_skill_certification_window",
    "people",
    "Agent skill certification state by skill",
    (
        "SELECT s.name AS skill, COUNT(*) AS holders, "
        "SUM(k.status = 'active') AS active_holders, "
        "SUM(k.status = 'active' AND k.level >= 4) AS expert_holders, "
        "SUM(k.status = 'active' AND k.expires_on IS NOT NULL "
        "AND k.expires_on < :as_of) AS past_expiry, "
        "SUM(k.status = 'active' AND k.expires_on BETWEEN :as_of "
        "AND date(:as_of, '+30 days')) AS expiring_30d, "
        "SUM(k.status = 'active' AND k.expires_on IS NULL) AS no_expiry, "
        "SUM(k.level) * 100 / COUNT(*) AS avg_level_x100 "
        "FROM agent_skill k JOIN skill s ON s.id = k.skill "
        "GROUP BY s.name ORDER BY past_expiry DESC, s.name"
    ),
    alert=("past_expiry", 0),
)

report(
    "shift_pattern_break_load",
    "people",
    "Shift pattern roster and break load",
    (
        "SELECT p.name AS pattern, p.status AS pattern_status, p.break_minutes, "
        "COUNT(r.id) AS roster_entries, "
        "COALESCE(SUM(r.status IN ('planned','published')), 0) AS upcoming_entries, "
        "COALESCE(SUM(r.status = 'worked'), 0) AS worked_entries, "
        "COALESCE(SUM(r.status = 'absent'), 0) AS absent_entries, "
        "COUNT(DISTINCT r.agent) AS agents, "
        "COALESCE(SUM(r.status = 'worked'), 0) * p.break_minutes AS worked_break_minutes "
        "FROM shift_pattern p LEFT JOIN roster_entry r ON r.pattern = p.id "
        "GROUP BY p.name, p.status, p.break_minutes ORDER BY roster_entries DESC, p.name"
    ),
    alert=("absent_entries", 2),
)

report(
    "roster_horizon_by_queue",
    "people",
    "Roster entries by queue and work horizon",
    (
        "SELECT COALESCE(q.name, 'no-queue') AS queue, "
        "CASE WHEN r.work_date < :as_of THEN 'past' "
        "WHEN r.work_date <= date(:as_of, '+7 days') THEN 'next_7d' "
        "WHEN r.work_date <= date(:as_of, '+30 days') THEN 'next_30d' ELSE 'later' END "
        "AS horizon, COUNT(*) AS entries, COUNT(DISTINCT r.agent) AS agents, "
        "SUM(r.status = 'planned') AS planned, SUM(r.status = 'published') AS published, "
        "SUM(r.status = 'worked') AS worked, SUM(r.status = 'absent') AS absent, "
        "MIN(r.work_date) AS earliest_work_date "
        "FROM roster_entry r LEFT JOIN queue q ON q.id = r.queue "
        "GROUP BY q.name, horizon ORDER BY earliest_work_date, queue"
    ),
    alert=("absent", 2),
)

report(
    "agent_assignment_depth",
    "people",
    "Team, skill, and roster depth by agent",
    (
        "SELECT a.name AS agent, a.status AS agent_status, "
        "(SELECT COUNT(*) FROM team_member m WHERE m.agent = a.id "
        "AND m.status = 'active') AS active_teams, "
        "(SELECT COUNT(*) FROM agent_skill k WHERE k.agent = a.id "
        "AND k.status = 'active') AS active_skills, "
        "(SELECT COALESCE(MAX(k.level), 0) FROM agent_skill k WHERE k.agent = a.id "
        "AND k.status = 'active') AS max_skill_level, "
        "(SELECT COUNT(*) FROM roster_entry r WHERE r.agent = a.id "
        "AND r.status IN ('planned','published')) AS upcoming_roster, "
        "(SELECT COUNT(*) FROM workstation w WHERE w.agent = a.id "
        "AND w.status = 'assigned') AS assigned_seats, "
        "(SELECT COUNT(*) FROM extension e WHERE e.agent = a.id "
        "AND e.status = 'assigned') AS assigned_extensions "
        "FROM agent a WHERE a.status != 'exited' "
        "ORDER BY active_skills DESC, a.name"
    ),
    alert=("upcoming_roster", 10),
)

report(
    "team_queue_role_coverage",
    "people",
    "Team role coverage by queue",
    (
        "SELECT COALESCE(q.name, 'no-queue') AS queue, COUNT(DISTINCT t.id) AS teams, "
        "COUNT(m.id) AS memberships, "
        "COALESCE(SUM(m.status = 'active' AND m.role = 'team_lead'), 0) AS team_leads, "
        "COALESCE(SUM(m.status = 'active' AND m.role = 'senior'), 0) AS seniors, "
        "COALESCE(SUM(m.status = 'active' AND m.role = 'qa'), 0) AS qa_members, "
        "COALESCE(SUM(m.status = 'active' AND m.role = 'agent'), 0) AS agents, "
        "(SELECT COALESCE(SUM(t2.max_size),0) FROM team t2 WHERE t2.queue IS t.queue) AS capacity "
        "FROM team t LEFT JOIN queue q ON q.id = t.queue "
        "LEFT JOIN team_member m ON m.team = t.id "
        "GROUP BY q.name ORDER BY queue"
    ),
    alert=("teams", 3),
)

report(
    "agent_hire_cohort_status",
    "people",
    "Agents by hire year and status",
    (
        "SELECT substr(hired_on, 1, 4) AS hire_year, COUNT(*) AS agents, "
        "SUM(status = 'active') AS active_agents, SUM(status = 'training') AS training_agents, "
        "SUM(status = 'on_leave') AS on_leave_agents, SUM(status = 'exited') AS exited_agents, "
        "SUM(status = 'applicant') AS applicants, "
        "SUM(status = 'exited') * 10000 / COUNT(*) AS exited_bp, "
        "COUNT(DISTINCT employment) AS employment_types "
        "FROM agent GROUP BY hire_year ORDER BY hire_year"
    ),
    alert=("exited_agents", 2),
)
