"""Workforce second review reports: forecast, adherence, and aux views.

Forecast workload multiplies contacts by handle seconds; service
snapshots keep offered, answered, and abandoned counts exact.
"""

from callline.reports_engine import report

report(
    "forecast_workload_review",
    "workforce",
    "Forecast workload per queue and date",
    (
        "SELECT q.code AS queue, f.forecast_date AS forecast_date, COUNT(*) AS "
        "intervals, SUM(f.expected_contacts) AS expected_contacts, "
        "SUM(f.expected_contacts * f.expected_aht_seconds) AS workload_seconds, "
        "SUM(f.status = 'published') AS published FROM forecast f JOIN queue q ON "
        "q.id = f.queue GROUP BY q.id, f.forecast_date ORDER BY f.forecast_date, "
        "q.code"
    ),
)

report(
    "staffing_shrinkage_band_review",
    "workforce",
    "Staffing plans by shrinkage band",
    (
        "SELECT CASE WHEN shrinkage_pct >= 30 THEN '30+' WHEN shrinkage_pct >= 15 "
        "THEN '15-29' ELSE 'below_15' END AS band, COUNT(*) AS plans, "
        "SUM(required_agents) AS required_agents, SUM(planned_agents) AS "
        "planned_agents FROM staffing_plan GROUP BY band ORDER BY band"
    ),
)

report(
    "adherence_kind_minutes_review",
    "workforce",
    "Adherence minutes by kind",
    (
        "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes, SUM(status = "
        "'confirmed') AS confirmed, SUM(status = 'excused') AS excused, "
        "COUNT(DISTINCT agent) AS agents FROM adherence_event GROUP BY kind ORDER BY "
        "kind"
    ),
)

report(
    "aux_code_category_review",
    "workforce",
    "Aux codes by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(paid) AS paid_codes, "
        "SUM(max_minutes) AS total_max_minutes, MAX(max_minutes) AS largest_max FROM "
        "aux_code GROUP BY category ORDER BY category"
    ),
)

report(
    "break_agent_minutes_review",
    "workforce",
    "Break minutes per agent",
    (
        "SELECT a.code AS agent, COUNT(b.id) AS breaks, SUM(b.minutes) AS minutes, "
        "SUM(b.status = 'flagged') AS flagged, MAX(b.minutes) AS longest_break FROM "
        "agent a JOIN break_entry b ON b.agent = a.id GROUP BY a.id ORDER BY minutes "
        "DESC, a.code"
    ),
    alert=("flagged", 0),
)

report(
    "service_snapshot_queue_review",
    "workforce",
    "Service snapshots per queue",
    (
        "SELECT q.code AS queue, COUNT(s.id) AS snapshots, SUM(s.offered) AS offered, "
        "SUM(s.answered) AS answered, SUM(s.abandoned) AS abandoned, SUM(s.answered) "
        "* 10000 / MAX(SUM(s.offered), 1) AS answered_bp FROM queue q JOIN "
        "service_snapshot s ON s.queue = q.id GROUP BY q.id ORDER BY q.code"
    ),
)
