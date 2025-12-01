"""Workforce review reports: forecast cover, adherence, service level.

Required-agent maths stays integer: expected contacts times handling
seconds over the interval, compared with planned agents after
shrinkage in basis points.
"""

from callline.reports_engine import report

report(
    "forecast_cover_review",
    "workforce",
    "Forecast demand against staffing plans per queue",
    (
        "SELECT q.code AS queue, (SELECT COUNT(*) FROM forecast f WHERE f.queue = "
        "q.id AND f.status = 'published') AS published_forecasts, (SELECT "
        "COALESCE(SUM(f.expected_contacts), 0) FROM forecast f WHERE f.queue = q.id "
        "AND f.status = 'published') AS expected_contacts, (SELECT "
        "COALESCE(SUM(f.expected_contacts * f.expected_aht_seconds), 0) FROM forecast "
        "f WHERE f.queue = q.id AND f.status = 'published') AS workload_seconds, "
        "(SELECT COALESCE(SUM(p.required_agents), 0) FROM staffing_plan p WHERE "
        "p.queue = q.id AND p.status IN ('approved','executed')) AS required_agents, "
        "(SELECT COALESCE(SUM(p.planned_agents), 0) FROM staffing_plan p WHERE "
        "p.queue = q.id AND p.status IN ('approved','executed')) AS planned_agents, "
        "(SELECT COALESCE(SUM(p.planned_agents), 0) FROM staffing_plan p WHERE "
        "p.queue = q.id AND p.status IN ('approved','executed')) - (SELECT "
        "COALESCE(SUM(p.required_agents), 0) FROM staffing_plan p WHERE p.queue = "
        "q.id AND p.status IN ('approved','executed')) AS agent_gap FROM queue q "
        "ORDER BY q.code"
    ),
)

report(
    "staffing_shrinkage_review",
    "workforce",
    "Staffing plans after shrinkage",
    (
        "SELECT p.code AS plan, q.code AS queue, p.status AS status, "
        "p.required_agents AS required_agents, p.planned_agents AS planned_agents, "
        "p.shrinkage_pct AS shrinkage_pct, p.planned_agents * (100 - p.shrinkage_pct) "
        "/ 100 AS effective_agents, p.planned_agents * (100 - p.shrinkage_pct) / 100 "
        "- p.required_agents AS effective_gap FROM staffing_plan p JOIN queue q ON "
        "q.id = p.queue ORDER BY p.code"
    ),
)

report(
    "adherence_kind_review",
    "workforce",
    "Adherence events by kind",
    (
        "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes, COUNT(DISTINCT "
        "agent) AS agents, SUM(status = 'confirmed') AS confirmed, SUM(status = "
        "'excused') AS excused, MAX(minutes) AS longest_event FROM adherence_event "
        "GROUP BY kind ORDER BY kind"
    ),
)

report(
    "agent_adherence_review",
    "workforce",
    "Adherence minutes per agent",
    (
        "SELECT a.code AS agent, COUNT(e.id) AS events, SUM(e.minutes) AS minutes, "
        "SUM(CASE WHEN e.status = 'confirmed' THEN e.minutes ELSE 0 END) AS "
        "confirmed_minutes, SUM(CASE WHEN e.status = 'excused' THEN e.minutes ELSE 0 "
        "END) AS excused_minutes FROM agent a JOIN adherence_event e ON e.agent = "
        "a.id GROUP BY a.id ORDER BY minutes DESC, a.code"
    ),
)

report(
    "aux_code_use_review",
    "workforce",
    "Aux-code use against minute budgets",
    (
        "SELECT x.code AS aux_code, x.name AS name, x.category AS category, x.paid AS "
        "paid, x.max_minutes AS max_minutes, (SELECT COUNT(*) FROM break_entry b "
        "WHERE b.aux_code = x.id) AS entries, (SELECT COALESCE(SUM(b.minutes), 0) "
        "FROM break_entry b WHERE b.aux_code = x.id) AS minutes, (SELECT COUNT(*) "
        "FROM break_entry b WHERE b.aux_code = x.id AND b.minutes > x.max_minutes) AS "
        "overruns FROM aux_code x ORDER BY x.code"
    ),
    alert=("overruns", 0),
)

report(
    "break_entry_review",
    "workforce",
    "Break entries by status",
    (
        "SELECT status, COUNT(*) AS entries, SUM(minutes) AS minutes, COUNT(DISTINCT "
        "agent) AS agents, MAX(minutes) AS longest_break, SUM(ended_at IS NULL) AS "
        "still_open FROM break_entry GROUP BY status ORDER BY status"
    ),
)

report(
    "service_level_review",
    "workforce",
    "Service snapshots by queue",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS snapshots, SUM(s.offered) AS offered, "
        "SUM(s.answered) AS answered, SUM(s.abandoned) AS abandoned, SUM(s.answered) "
        "* 10000 / MAX(SUM(s.offered), 1) AS answered_bp, SUM(s.abandoned) * 10000 / "
        "MAX(SUM(s.offered), 1) AS abandoned_bp, MAX(s.avg_wait_seconds) AS "
        "worst_avg_wait FROM queue q JOIN service_snapshot s ON s.queue = q.id GROUP "
        "BY q.id ORDER BY q.code"
    ),
)

report(
    "forecast_interval_review",
    "workforce",
    "Forecast intervals by date",
    (
        "SELECT forecast_date, COUNT(*) AS intervals, COUNT(DISTINCT queue) AS "
        "queues, SUM(expected_contacts) AS expected_contacts, SUM(expected_contacts * "
        "expected_aht_seconds) AS workload_seconds, MAX(expected_aht_seconds) AS "
        "longest_aht FROM forecast WHERE status = 'published' GROUP BY forecast_date "
        "ORDER BY forecast_date"
    ),
)
