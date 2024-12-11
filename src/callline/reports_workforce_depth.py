"""Report declarations: workforce depth views.

Second-order workforce views: forecast interval load, staffing
shrinkage load, adherence kind load, aux category load, break
agent load, snapshot queue load, queue workforce depth, and agent
adherence depth. Shares are basis points.
"""

from callline.reports_engine import report

report(
    "forecast_interval_load",
    "workforce",
    "Forecasts by interval",
    (
        "SELECT interval_start, COUNT(*) AS forecasts, SUM(expected_contacts) AS contacts, "
        "SUM(expected_aht_seconds) * 100 / COUNT(*) AS avg_aht_x100, "
        "SUM(status = 'published') AS published FROM forecast "
        "GROUP BY interval_start ORDER BY interval_start"
    ),
)
report(
    "staffing_shrinkage_load",
    "workforce",
    "Staffing plans by shrinkage",
    (
        "SELECT shrinkage_pct, COUNT(*) AS plans, SUM(required_agents) AS required_agents, "
        "SUM(planned_agents) AS planned_agents, SUM(status = 'approved') AS approved "
        "FROM staffing_plan GROUP BY shrinkage_pct ORDER BY shrinkage_pct"
    ),
)
report(
    "adherence_kind_load",
    "workforce",
    "Adherence events by kind",
    (
        "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes, "
        "SUM(status = 'confirmed') AS confirmed, COUNT(DISTINCT agent) AS agents "
        "FROM adherence_event GROUP BY kind ORDER BY kind"
    ),
    alert=("minutes", 120),
)
report(
    "aux_category_load",
    "workforce",
    "Aux codes by category",
    (
        "SELECT category, COUNT(*) AS codes, SUM(paid) AS paid, "
        "MAX(max_minutes) AS max_minutes, SUM(status = 'active') AS active "
        "FROM aux_code GROUP BY category ORDER BY category"
    ),
)
report(
    "break_agent_load",
    "workforce",
    "Breaks by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS breaks, SUM(b.minutes) AS minutes, "
        "SUM(b.status = 'flagged') AS flagged, MAX(b.minutes) AS max_minutes "
        "FROM break_entry b JOIN agent a ON a.id = b.agent "
        "GROUP BY a.name ORDER BY a.name"
    ),
    alert=("flagged", 1),
)
report(
    "snapshot_queue_load",
    "workforce",
    "Service snapshots by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots, SUM(s.offered) AS offered, "
        "SUM(s.answered) AS answered, SUM(s.abandoned) AS abandoned, "
        "SUM(s.answered) * 10000 / MAX(SUM(s.offered), 1) AS answered_bp "
        "FROM service_snapshot s JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name ORDER BY q.name"
    ),
)
report(
    "queue_workforce_depth",
    "workforce",
    "Workforce depth by queue",
    (
        "SELECT q.name AS queue, "
        "(SELECT COUNT(*) FROM forecast f WHERE f.queue = q.id) AS forecasts, "
        "(SELECT COUNT(*) FROM staffing_plan p WHERE p.queue = q.id) AS plans, "
        "(SELECT COUNT(*) FROM service_snapshot s WHERE s.queue = q.id) AS snapshots "
        "FROM queue q WHERE EXISTS (SELECT 1 FROM forecast f WHERE f.queue = q.id) "
        "ORDER BY q.name"
    ),
)
report(
    "agent_adherence_depth",
    "workforce",
    "Adherence depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM adherence_event e WHERE e.agent = a.id) AS events, "
        "(SELECT COALESCE(SUM(minutes), 0) FROM adherence_event e WHERE e.agent = a.id) "
        "AS adherence_minutes, "
        "(SELECT COALESCE(SUM(minutes), 0) FROM break_entry b WHERE b.agent = a.id) "
        "AS break_minutes FROM agent a "
        "WHERE EXISTS (SELECT 1 FROM adherence_event e WHERE e.agent = a.id) ORDER BY a.name"
    ),
)
