"""People-depth reports: language cover by team and pattern load.

Pattern duration is wall-clock minutes from the ``HH:MM`` start and end,
wrapping past midnight when the end is not after the start; net minutes
deduct the declared break. Ratios are integer basis points.
"""

from callline.reports_engine import report

report(
    "language_coverage_by_team",
    "people",
    "Language coverage within each team",
    (
        "WITH per_team AS (SELECT t.name AS team, COUNT(m.id) AS members, "
        "COALESCE(SUM(instr(',' || replace(lower(ag.languages), ' ', '') || ',', ',en,') > 0), 0) "
        "AS en, COALESCE(SUM(instr(',' || replace(lower(ag.languages), ' ', '') || ',', ',ar,') "
        "> 0), 0) AS ar, COALESCE(SUM(instr(',' || replace(lower(ag.languages), ' ', '') || ',', "
        "',fr,') > 0), 0) AS fr, COALESCE(SUM(instr(',' || replace(lower(ag.languages), ' ', '') "
        "|| ',', ',es,') > 0), 0) AS es, COALESCE(SUM(instr(',' || "
        "replace(lower(ag.languages), ' ', '') || ',', ',de,') > 0), 0) AS de, "
        "COALESCE(SUM(instr(ag.languages, ',') > 0), 0) AS multilingual FROM team t "
        "LEFT JOIN team_member m ON m.team = t.id AND m.status = 'active' "
        "LEFT JOIN agent ag ON ag.id = m.agent GROUP BY t.id, t.name) "
        "SELECT team, members, en, ar, fr, es, de, multilingual, multilingual * 10000 / "
        "MAX(members, 1) AS multilingual_bp, (en = 0) + (ar = 0) + (fr = 0) + (es = 0) + "
        "(de = 0) AS uncovered_languages FROM per_team ORDER BY uncovered_languages DESC, team"
    ),
    alert=("uncovered_languages", 2),
)

report(
    "pattern_load_by_pattern",
    "people",
    "Shift pattern duration and roster load",
    (
        "WITH per_pattern AS (SELECT p.name AS pattern, p.status, p.start_time, p.end_time, "
        "p.break_minutes, CASE WHEN (substr(p.end_time, 1, 2) * 60 + substr(p.end_time, 4, 2)) "
        "- (substr(p.start_time, 1, 2) * 60 + substr(p.start_time, 4, 2)) <= 0 THEN "
        "(substr(p.end_time, 1, 2) * 60 + substr(p.end_time, 4, 2)) - "
        "(substr(p.start_time, 1, 2) * 60 + substr(p.start_time, 4, 2)) + 1440 ELSE "
        "(substr(p.end_time, 1, 2) * 60 + substr(p.end_time, 4, 2)) - "
        "(substr(p.start_time, 1, 2) * 60 + substr(p.start_time, 4, 2)) END AS gross_minutes, "
        "COUNT(r.id) AS roster_entries, COUNT(DISTINCT r.agent) AS agents, "
        "COALESCE(SUM(r.status = 'published'), 0) AS published, "
        "COALESCE(SUM(r.status = 'worked'), 0) AS worked, "
        "COALESCE(SUM(r.status = 'absent'), 0) AS absent, "
        "COALESCE(SUM(r.status = 'cancelled'), 0) AS cancelled FROM shift_pattern p "
        "LEFT JOIN roster_entry r ON r.pattern = p.id GROUP BY p.id, p.name, p.status, "
        "p.start_time, p.end_time, p.break_minutes) SELECT pattern, status, start_time, "
        "end_time, break_minutes, gross_minutes, gross_minutes - break_minutes AS net_minutes, "
        "roster_entries, agents, published, worked, absent, cancelled, absent * 10000 / "
        "MAX(worked + absent, 1) AS absent_bp FROM per_pattern "
        "ORDER BY roster_entries DESC, pattern"
    ),
    alert=("absent_bp", 2000),
)

report(
    "roster_load_by_weekday",
    "people",
    "Roster load and absence by weekday",
    (
        "WITH days(code, weekday) AS (VALUES ('0', 'sunday'), ('1', 'monday'), "
        "('2', 'tuesday'), ('3', 'wednesday'), ('4', 'thursday'), ('5', 'friday'), "
        "('6', 'saturday')) SELECT d.weekday AS weekday, COUNT(r.id) AS entries, "
        "COUNT(DISTINCT r.agent) AS agents, COUNT(DISTINCT r.pattern) AS patterns, "
        "COALESCE(SUM(r.status = 'planned'), 0) AS planned, "
        "COALESCE(SUM(r.status = 'published'), 0) AS published, "
        "COALESCE(SUM(r.status = 'worked'), 0) AS worked, "
        "COALESCE(SUM(r.status = 'absent'), 0) AS absent, "
        "COALESCE(SUM(r.status = 'cancelled'), 0) AS cancelled, "
        "COALESCE(SUM(r.status = 'absent'), 0) * 10000 / "
        "MAX(COALESCE(SUM(r.status IN ('worked','absent')), 0), 1) AS absent_bp, "
        "COUNT(r.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM roster_entry), 1) AS share_bp FROM days d "
        "LEFT JOIN roster_entry r ON strftime('%w', r.work_date) = d.code "
        "GROUP BY d.code, d.weekday ORDER BY entries DESC, d.code"
    ),
    alert=("absent_bp", 2000),
)

report(
    "roster_load_by_agent_window",
    "people",
    "Planned and published roster load in the next fourteen days",
    (
        "SELECT ag.name AS agent, ag.status AS agent_status, COUNT(*) AS entries, "
        "SUM(r.status = 'planned') AS planned, SUM(r.status = 'published') AS published, "
        "COUNT(DISTINCT r.pattern) AS patterns, COUNT(DISTINCT r.queue) AS queues, "
        "(unixepoch(MAX(r.work_date)) - unixepoch(MIN(r.work_date))) / 86400 AS span_days, "
        "SUM(r.status = 'planned') * 10000 / COUNT(*) AS unpublished_bp "
        "FROM roster_entry r JOIN agent ag ON ag.id = r.agent WHERE "
        "r.status IN ('planned','published') AND "
        "(unixepoch(r.work_date) - unixepoch(:as_of)) / 86400 BETWEEN 0 AND 13 "
        "GROUP BY ag.id, ag.name, ag.status ORDER BY entries DESC, agent"
    ),
    alert=("planned", 0),
)

report(
    "agent_tenure_bands",
    "people",
    "Agents by tenure band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-89', -100000, 89), ('90-364', 90, 364), "
        "('365-729', 365, 729), ('730+', 730, 100000)) SELECT b.band AS band, COUNT(ag.id) AS "
        "agents, COALESCE(SUM(ag.status = 'active'), 0) AS active, "
        "COALESCE(SUM(ag.status = 'training'), 0) AS training, "
        "COALESCE(SUM(ag.status = 'on_leave'), 0) AS on_leave, COUNT(ag.id) * 10000 / "
        "MAX((SELECT COUNT(*) FROM agent WHERE status != 'exited'), 1) AS share_bp, "
        "COALESCE(SUM((unixepoch(:as_of) - unixepoch(ag.hired_on)) / 86400), 0) * 10 / "
        "MAX(COUNT(ag.id), 1) AS avg_days_x10 FROM bands b LEFT JOIN agent ag ON "
        "ag.status != 'exited' AND (unixepoch(:as_of) - unixepoch(ag.hired_on)) / 86400 "
        "BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("share_bp", 4000),
)

report(
    "tenure_mix_by_team",
    "people",
    "Tenure mix within each team",
    (
        "SELECT t.name AS team, COUNT(m.id) AS members, "
        "COALESCE(SUM((unixepoch(:as_of) - unixepoch(ag.hired_on)) / 86400), 0) * 10 / "
        "MAX(COUNT(m.id), 1) AS avg_tenure_days_x10, COALESCE(SUM((unixepoch(:as_of) - "
        "unixepoch(ag.hired_on)) / 86400 < 90), 0) AS new_under_90, "
        "COALESCE(SUM((unixepoch(:as_of) - unixepoch(ag.hired_on)) / 86400 BETWEEN 90 AND 364), "
        "0) AS established_90_364, COALESCE(SUM((unixepoch(:as_of) - unixepoch(ag.hired_on)) "
        "/ 86400 >= 365), 0) AS veteran_365_plus, COALESCE(SUM((unixepoch(:as_of) - "
        "unixepoch(ag.hired_on)) / 86400 < 90), 0) * 10000 / MAX(COUNT(m.id), 1) AS new_bp, "
        "COALESCE(SUM((unixepoch(:as_of) - unixepoch(ag.hired_on)) / 86400 >= 365), 0) * 10000 / "
        "MAX(COUNT(m.id), 1) AS veteran_bp, COALESCE(MAX((unixepoch(:as_of) - "
        "unixepoch(ag.hired_on)) / 86400), 0) AS oldest_days FROM team t "
        "LEFT JOIN team_member m ON m.team = t.id AND m.status = 'active' "
        "LEFT JOIN agent ag ON ag.id = m.agent GROUP BY t.id, t.name "
        "ORDER BY new_bp DESC, team"
    ),
    alert=("new_bp", 5000),
)

report(
    "tenure_mix_by_employment",
    "people",
    "Tenure mix by employment type",
    (
        "SELECT employment, COUNT(*) AS agents, SUM(status = 'active') AS active, "
        "SUM(status = 'training') AS training, SUM(status = 'on_leave') AS on_leave, "
        "SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400) * 10 / COUNT(*) "
        "AS avg_days_x10, SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400 < 90) "
        "AS new_under_90, SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400 >= 365) "
        "AS veteran_365_plus, SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400 < 90) "
        "* 10000 / COUNT(*) AS new_bp, SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400 "
        ">= 365) * 10000 / COUNT(*) AS veteran_bp FROM agent WHERE status != 'exited' "
        "GROUP BY employment ORDER BY agents DESC, employment"
    ),
    alert=("new_bp", 5000),
)

report(
    "hiring_cohort_tenure_by_year",
    "people",
    "Hiring cohort size and tenure by year",
    (
        "SELECT substr(hired_on, 1, 4) AS cohort, COUNT(*) AS agents, "
        "SUM(status = 'active') AS active, SUM(status = 'training') AS training, "
        "SUM(status = 'on_leave') AS on_leave, SUM(status = 'exited') AS exited, "
        "SUM((unixepoch(:as_of) - unixepoch(hired_on)) / 86400) * 10 / COUNT(*) "
        "AS avg_days_x10, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM agent), 1) AS share_bp "
        "FROM agent GROUP BY cohort ORDER BY cohort"
    ),
    alert=("share_bp", 5000),
)

report(
    "team_queue_capacity_by_queue",
    "people",
    "Team capacity grouped by linked queue",
    (
        "WITH per_team AS (SELECT t.id, t.queue, t.status, t.max_size, COUNT(m.id) AS members, "
        "COALESCE(SUM(m.role = 'team_lead'), 0) AS leads FROM team t LEFT JOIN team_member m "
        "ON m.team = t.id AND m.status = 'active' AND t.status != 'disbanded' "
        "GROUP BY t.id, t.queue, t.status, t.max_size) "
        "SELECT COALESCE(q.name, 'unassigned') AS queue, COUNT(*) AS teams, "
        "SUM(p.status = 'active') AS active_teams, "
        "SUM(CASE WHEN p.status != 'disbanded' THEN p.max_size ELSE 0 END) AS capacity, "
        "SUM(p.members) AS members, SUM(CASE WHEN p.status != 'disbanded' THEN p.max_size "
        "ELSE 0 END) - SUM(p.members) AS headroom, SUM(p.members) * 10000 / "
        "MAX(SUM(CASE WHEN p.status != 'disbanded' THEN p.max_size ELSE 0 END), 1) "
        "AS utilisation_bp, SUM(p.leads) AS leads FROM per_team p "
        "LEFT JOIN queue q ON q.id = p.queue GROUP BY q.id, q.name "
        "ORDER BY utilisation_bp DESC, queue"
    ),
    alert=("utilisation_bp", 8999),
)
