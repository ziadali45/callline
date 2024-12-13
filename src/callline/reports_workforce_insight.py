"""Report declarations: workforce insight depth.

Second-order workforce views: forecast interval load, staffing plan
horizon, adherence weekday shape, aux category use, break duration
bands, snapshot hour profile, and per-queue planning depth. Shares
are integer basis points; time views take ``as_of`` bound.
"""

from callline.reports_engine import report

report(
    "forecast_interval_load_by_queue",
    "workforce",
    "Forecast contacts and workload by queue interval",
    (
        "SELECT q.name AS queue, f.interval_start AS interval_start, COUNT(*) AS forecasts, "
        "SUM(f.expected_contacts) AS expected_contacts, "
        "SUM(f.expected_contacts * f.expected_aht_seconds) AS workload_seconds, "
        "SUM(f.status = 'published') AS published, SUM(f.status = 'draft') AS draft, "
        "SUM(f.expected_aht_seconds) * 100 / COUNT(*) AS avg_aht_x100 "
        "FROM forecast f JOIN queue q ON q.id = f.queue "
        "GROUP BY q.name, f.interval_start ORDER BY q.name, f.interval_start"
    ),
    alert=("draft", 2),
)

report(
    "staffing_plan_horizon_by_queue",
    "workforce",
    "Staffing plans by queue and plan horizon",
    (
        "SELECT q.name AS queue, CASE WHEN p.plan_date < :as_of THEN 'past' "
        "WHEN p.plan_date <= date(:as_of, '+7 days') THEN 'next_7d' "
        "WHEN p.plan_date <= date(:as_of, '+30 days') THEN 'next_30d' ELSE 'later' END "
        "AS horizon, COUNT(*) AS plans, SUM(p.required_agents) AS required_agents, "
        "SUM(p.planned_agents) AS planned_agents, "
        "SUM(p.planned_agents - p.required_agents) AS headroom, "
        "SUM(p.status = 'approved') AS approved, SUM(p.status = 'executed') AS executed, "
        "MIN(p.plan_date) AS earliest_plan_date "
        "FROM staffing_plan p JOIN queue q ON q.id = p.queue "
        "GROUP BY q.name, horizon ORDER BY earliest_plan_date, q.name"
    ),
    alert=("headroom", 10),
)

report(
    "adherence_weekday_kind_mix",
    "workforce",
    "Adherence events by weekday and kind",
    (
        "SELECT CAST(strftime('%w', occurred_at) AS INTEGER) AS weekday, kind, "
        "COUNT(*) AS events, SUM(minutes) AS minutes, "
        "SUM(status = 'recorded') AS recorded, SUM(status = 'excused') AS excused, "
        "SUM(status = 'confirmed') AS confirmed, COUNT(DISTINCT agent) AS agents, "
        "SUM(minutes) * 100 / COUNT(*) AS avg_minutes_x100 "
        "FROM adherence_event GROUP BY weekday, kind ORDER BY weekday, kind"
    ),
    alert=("confirmed", 3),
)

report(
    "aux_category_use",
    "workforce",
    "Aux code use by category",
    (
        "SELECT a.category AS category, COUNT(DISTINCT a.id) AS codes, "
        "COUNT(DISTINCT CASE WHEN a.status = 'active' THEN a.id END) AS active_codes, "
        "COUNT(DISTINCT CASE WHEN a.paid = 1 THEN a.id END) AS paid_codes, "
        "COUNT(b.id) AS breaks, COALESCE(SUM(b.minutes), 0) AS break_minutes, "
        "COALESCE(SUM(b.status = 'flagged'), 0) AS flagged_breaks, "
        "COALESCE(SUM(b.status = 'open'), 0) AS open_breaks "
        "FROM aux_code a LEFT JOIN break_entry b ON b.aux_code = a.id "
        "GROUP BY a.category ORDER BY a.category"
    ),
    alert=("flagged_breaks", 2),
)

report(
    "break_duration_bands_by_agent",
    "workforce",
    "Break duration bands by agent",
    (
        "SELECT a.name AS agent, CASE WHEN b.minutes <= 15 THEN 'up_to_15' "
        "WHEN b.minutes <= 30 THEN '16_30' WHEN b.minutes <= 60 THEN '31_60' "
        "ELSE 'over_60' END AS duration_band, COUNT(*) AS breaks, "
        "SUM(b.minutes) AS minutes, SUM(b.status = 'flagged') AS flagged, "
        "SUM(b.status = 'open') AS open_breaks, MAX(b.minutes) AS longest_break "
        "FROM break_entry b JOIN agent a ON a.id = b.agent "
        "GROUP BY a.name, duration_band ORDER BY a.name, MIN(b.minutes)"
    ),
    alert=("flagged", 1),
)

report(
    "service_snapshot_hour_profile",
    "workforce",
    "Service snapshot volume by capture hour",
    (
        "SELECT CAST(strftime('%H', captured_at) AS INTEGER) AS capture_hour, "
        "COUNT(*) AS snapshots, SUM(offered) AS offered, SUM(answered) AS answered, "
        "SUM(abandoned) AS abandoned, "
        "SUM(answered) * 10000 / MAX(SUM(offered), 1) AS answer_bp, "
        "SUM(abandoned) * 10000 / MAX(SUM(offered), 1) AS abandon_bp, "
        "SUM(avg_wait_seconds * offered) / MAX(SUM(offered), 1) AS weighted_wait_seconds, "
        "SUM(status = 'reviewed') AS reviewed "
        "FROM service_snapshot GROUP BY capture_hour ORDER BY capture_hour"
    ),
    alert=("abandoned", 20),
)

report(
    "queue_planning_depth",
    "workforce",
    "Forecast, staffing, and snapshot depth by queue",
    (
        "SELECT q.name AS queue, q.status AS queue_status, "
        "(SELECT COUNT(*) FROM forecast f WHERE f.queue = q.id "
        "AND f.status = 'published') AS published_forecasts, "
        "(SELECT COALESCE(SUM(f.expected_contacts), 0) FROM forecast f "
        "WHERE f.queue = q.id AND f.status = 'published') AS expected_contacts, "
        "(SELECT COUNT(*) FROM staffing_plan p WHERE p.queue = q.id "
        "AND p.status IN ('approved','executed')) AS live_plans, "
        "(SELECT COALESCE(SUM(p.planned_agents - p.required_agents), 0) "
        "FROM staffing_plan p WHERE p.queue = q.id "
        "AND p.status IN ('approved','executed')) AS plan_headroom, "
        "(SELECT COUNT(*) FROM service_snapshot s WHERE s.queue = q.id) AS snapshots, "
        "(SELECT COALESCE(SUM(s.abandoned), 0) FROM service_snapshot s "
        "WHERE s.queue = q.id) AS abandoned "
        "FROM queue q ORDER BY q.name"
    ),
    alert=("abandoned", 20),
)

report(
    "staffing_shrinkage_bands",
    "workforce",
    "Staffing plans by shrinkage band",
    (
        "SELECT CASE WHEN shrinkage_pct < 10 THEN 'under_10' "
        "WHEN shrinkage_pct < 20 THEN '10_19' WHEN shrinkage_pct < 30 THEN '20_29' "
        "ELSE '30_plus' END AS shrinkage_band, COUNT(*) AS plans, "
        "SUM(required_agents) AS required_agents, SUM(planned_agents) AS planned_agents, "
        "SUM(status = 'approved') AS approved, SUM(status = 'executed') AS executed, "
        "COUNT(DISTINCT queue) AS queues "
        "FROM staffing_plan GROUP BY shrinkage_band ORDER BY MIN(shrinkage_pct)"
    ),
    alert=("plans", 5),
)
