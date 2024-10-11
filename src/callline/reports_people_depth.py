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
