"""Report declarations: workforce desk depth over forecasts and people.

Second-order views the base workforce reports do not give: forecast
variance against snapshots without join fan-out, staffing gap bands and
shrinkage exposure, adherence mix, aux paid share and break headroom.
Ratios are integer basis points by cross-multiplication
(``part * 10000 / whole``); times arrive as the bound ``:as_of``
parameter, never the wall clock.
"""

from callline.reports_engine import report

report(
    "forecast_snapshot_variance_by_queue",
    "workforce",
    "Published forecast against snapshot offered by queue",
    (
        "SELECT q.name AS queue, f.intervals AS intervals, "
        "f.expected AS expected, COALESCE(s.snapshots, 0) AS snapshots, "
        "COALESCE(s.offered, 0) AS offered, "
        "COALESCE(s.offered, 0) - f.expected AS variance, "
        "CASE WHEN f.expected = 0 THEN NULL "
        "ELSE ((COALESCE(s.offered, 0) - f.expected) * 10000) / f.expected END "
        "AS variance_bp, "
        "CASE WHEN f.expected = 0 THEN NULL "
        "ELSE (ABS(COALESCE(s.offered, 0) - f.expected) * 10000) / f.expected END "
        "AS abs_variance_bp FROM queue q JOIN ("
        "SELECT queue, COUNT(*) AS intervals, SUM(expected_contacts) AS expected "
        "FROM forecast WHERE status = 'published' GROUP BY queue) f "
        "ON f.queue = q.id LEFT JOIN ("
        "SELECT queue, COUNT(*) AS snapshots, SUM(offered) AS offered "
        "FROM service_snapshot GROUP BY queue) s ON s.queue = q.id "
        "ORDER BY abs_variance_bp DESC, q.name"
    ),
    alert=("abs_variance_bp", 1000),
)

report(
    "forecast_aht_load_by_queue",
    "workforce",
    "Forecast handle-time load by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS intervals, "
        "SUM(f.expected_contacts) AS expected, "
        "SUM(f.expected_contacts * f.expected_aht_seconds) AS workload_seconds, "
        "CASE WHEN SUM(f.expected_contacts) = 0 THEN NULL "
        "ELSE (SUM(f.expected_contacts * f.expected_aht_seconds) * 100) "
        "/ SUM(f.expected_contacts) END AS avg_aht_x100, "
        "MAX(f.expected_contacts) AS peak_interval_contacts, "
        "MAX(f.expected_aht_seconds) AS peak_aht_seconds "
        "FROM forecast f JOIN queue q ON q.id = f.queue "
        "WHERE f.status = 'published' GROUP BY q.name "
        "ORDER BY workload_seconds DESC, q.name"
    ),
    alert=("workload_seconds", 360000),
)

report(
    "staffing_gap_bands",
    "workforce",
    "Approved staffing plans by planned-minus-required band",
    (
        "SELECT CASE WHEN planned_agents - required_agents < 0 THEN 'short' "
        "WHEN planned_agents - required_agents = 0 THEN 'exact' "
        "WHEN planned_agents - required_agents <= 2 THEN 'lean' "
        "ELSE 'padded' END AS band, COUNT(*) AS plans, "
        "SUM(required_agents) AS required, SUM(planned_agents) AS planned, "
        "SUM(planned_agents - required_agents) AS gap, "
        "MIN(planned_agents - required_agents) AS worst_gap "
        "FROM staffing_plan WHERE status IN ('approved', 'executed') "
        "GROUP BY band ORDER BY worst_gap, band"
    ),
)

report(
    "staffing_coverage_by_queue",
    "workforce",
    "Effective staffing coverage by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS plans, "
        "SUM(p.required_agents) AS required, SUM(p.planned_agents) AS planned, "
        "SUM(p.planned_agents * (100 - p.shrinkage_pct)) / 100 AS effective, "
        "SUM(p.required_agents) - "
        "SUM(p.planned_agents * (100 - p.shrinkage_pct)) / 100 AS shortfall, "
        "CASE WHEN SUM(p.required_agents) = 0 THEN NULL "
        "ELSE ((SUM(p.planned_agents * (100 - p.shrinkage_pct)) / 100) * 10000) "
        "/ SUM(p.required_agents) END AS coverage_bp, "
        "MIN(p.planned_agents - p.required_agents) AS worst_gap "
        "FROM staffing_plan p JOIN queue q ON q.id = p.queue "
        "WHERE p.status IN ('approved', 'executed') GROUP BY q.name "
        "ORDER BY coverage_bp, q.name"
    ),
    alert=("shortfall", 0),
)

report(
    "shrinkage_exposure_by_queue",
    "workforce",
    "Shrinkage exposure in approved staffing plans by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS plans, "
        "SUM(p.planned_agents) AS planned, "
        "SUM(p.planned_agents * p.shrinkage_pct) AS exposed_agents_x100, "
        "(SUM(p.shrinkage_pct) * 100) / COUNT(*) AS avg_shrinkage_x100, "
        "MAX(p.shrinkage_pct) AS max_shrinkage_pct, "
        "SUM(CASE WHEN p.shrinkage_pct >= 25 THEN 1 ELSE 0 END) AS high_shrinkage_plans "
        "FROM staffing_plan p JOIN queue q ON q.id = p.queue "
        "WHERE p.status IN ('approved', 'executed') GROUP BY q.name "
        "ORDER BY exposed_agents_x100 DESC, q.name"
    ),
    alert=("high_shrinkage_plans", 0),
)

report(
    "adherence_kind_mix_by_agent",
    "workforce",
    "Confirmed adherence minutes by agent and kind",
    (
        "SELECT a.name AS agent, e.kind AS kind, COUNT(*) AS events, "
        "SUM(e.minutes) AS minutes, MAX(e.minutes) AS worst_minutes, "
        "(SUM(e.minutes) * 10000) / t.total_minutes AS share_bp "
        "FROM adherence_event e JOIN agent a ON a.id = e.agent JOIN ("
        "SELECT agent, SUM(minutes) AS total_minutes FROM adherence_event "
        "WHERE status = 'confirmed' GROUP BY agent) t ON t.agent = e.agent "
        "WHERE e.status = 'confirmed' GROUP BY a.name, e.kind, t.total_minutes "
        "ORDER BY minutes DESC, a.name, e.kind"
    ),
    alert=("minutes", 60),
)

report(
    "adherence_excused_share_by_kind",
    "workforce",
    "Adherence outcome share by kind",
    (
        "SELECT kind, COUNT(*) AS events, "
        "SUM(CASE WHEN status = 'recorded' THEN 1 ELSE 0 END) AS recorded, "
        "SUM(CASE WHEN status = 'excused' THEN 1 ELSE 0 END) AS excused, "
        "SUM(CASE WHEN status = 'confirmed' THEN 1 ELSE 0 END) AS confirmed, "
        "SUM(CASE WHEN status = 'confirmed' THEN minutes ELSE 0 END) "
        "AS confirmed_minutes, "
        "(SUM(CASE WHEN status = 'excused' THEN 1 ELSE 0 END) * 10000) / COUNT(*) "
        "AS excused_bp FROM adherence_event GROUP BY kind "
        "ORDER BY confirmed_minutes DESC, kind"
    ),
    alert=("recorded", 0),
)

report(
    "aux_paid_share_by_category",
    "workforce",
    "Aux break minutes paid share by category",
    (
        "SELECT x.category AS category, COUNT(DISTINCT x.id) AS codes, "
        "COUNT(b.id) AS breaks, COALESCE(SUM(b.minutes), 0) AS minutes, "
        "COALESCE(SUM(CASE WHEN x.paid = 1 THEN b.minutes ELSE 0 END), 0) "
        "AS paid_minutes, "
        "COALESCE(SUM(CASE WHEN x.paid = 0 THEN b.minutes ELSE 0 END), 0) "
        "AS unpaid_minutes, "
        "CASE WHEN COALESCE(SUM(b.minutes), 0) = 0 THEN NULL "
        "ELSE (COALESCE(SUM(CASE WHEN x.paid = 1 THEN b.minutes ELSE 0 END), 0) "
        "* 10000) / SUM(b.minutes) END AS paid_bp "
        "FROM aux_code x LEFT JOIN break_entry b ON b.aux_code = x.id "
        "GROUP BY x.category ORDER BY minutes DESC, x.category"
    ),
    alert=("unpaid_minutes", 120),
)

report(
    "break_overrun_by_agent",
    "workforce",
    "Closed break headroom against aux limits by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS breaks, SUM(b.minutes) AS minutes, "
        "SUM(x.max_minutes) AS limit_minutes, "
        "SUM(x.max_minutes - b.minutes) AS headroom_minutes, "
        "SUM(CASE WHEN b.minutes * 100 >= x.max_minutes * 80 THEN 1 ELSE 0 END) "
        "AS near_limit, "
        "SUM(CASE WHEN b.minutes >= x.max_minutes THEN 1 ELSE 0 END) AS at_limit, "
        "SUM(CASE WHEN b.status = 'flagged' THEN 1 ELSE 0 END) AS flagged, "
        "CASE WHEN SUM(x.max_minutes) = 0 THEN NULL "
        "ELSE (SUM(b.minutes) * 10000) / SUM(x.max_minutes) END AS utilisation_bp "
        "FROM break_entry b JOIN agent a ON a.id = b.agent "
        "JOIN aux_code x ON x.id = b.aux_code "
        "WHERE b.status IN ('closed', 'flagged') GROUP BY a.name "
        "ORDER BY near_limit DESC, minutes DESC, a.name"
    ),
    alert=("near_limit", 0),
)

report(
    "break_open_age_by_agent",
    "workforce",
    "Open breaks by age and agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS open_breaks, "
        "SUM(b.minutes) AS planned_minutes, "
        "SUM(CASE WHEN unixepoch(:as_of) - unixepoch(b.started_at) >= 7200 "
        "THEN 1 ELSE 0 END) AS stale_over_2h, "
        "SUM(CASE WHEN unixepoch(:as_of) - unixepoch(b.started_at) "
        "BETWEEN 3600 AND 7199 THEN 1 ELSE 0 END) AS aged_1_to_2h, "
        "MAX((unixepoch(:as_of) - unixepoch(b.started_at)) / 3600) "
        "AS oldest_age_hours "
        "FROM break_entry b JOIN agent a ON a.id = b.agent "
        "WHERE b.status = 'open' GROUP BY a.name "
        "ORDER BY stale_over_2h DESC, a.name"
    ),
    alert=("stale_over_2h", 0),
)
