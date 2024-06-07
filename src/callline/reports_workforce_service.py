"""Report declarations: workforce service depth over snapshots and rosters.

Service-level bands, abandon-risk queues, snapshot review backlog and
the alignment of rosters and shifts against staffing plans. Ratios are
integer basis points by cross-multiplication (``part * 10000 / whole``)
so figures stay exact; ages use the bound ``:as_of`` parameter with
``unixepoch`` day arithmetic, never the wall clock.
"""

from callline.reports_engine import report

report(
    "service_level_bands_by_queue",
    "workforce",
    "Service snapshot answer and abandon bands by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots, SUM(s.offered) AS offered, "
        "SUM(s.answered) AS answered, SUM(s.abandoned) AS abandoned, "
        "SUM(s.offered - s.answered - s.abandoned) AS unaccounted, "
        "CASE WHEN SUM(s.offered) = 0 THEN NULL "
        "ELSE (SUM(s.answered) * 10000) / SUM(s.offered) END AS answer_bp, "
        "CASE WHEN SUM(s.offered) = 0 THEN NULL "
        "ELSE (SUM(s.abandoned) * 10000) / SUM(s.offered) END AS abandon_bp, "
        "CASE WHEN SUM(s.offered) = 0 THEN NULL "
        "ELSE (SUM(s.avg_wait_seconds * s.offered) * 100) / SUM(s.offered) END "
        "AS avg_wait_x100, MAX(s.avg_wait_seconds) AS worst_wait_seconds "
        "FROM service_snapshot s JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name ORDER BY abandon_bp DESC, q.name"
    ),
    alert=("abandon_bp", 500),
)

report(
    "abandon_risk_queues",
    "workforce",
    "Queues at or above five percent abandonment",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots, SUM(s.offered) AS offered, "
        "SUM(s.abandoned) AS abandoned, "
        "(SUM(s.abandoned) * 10000) / SUM(s.offered) AS abandon_bp, "
        "MAX(CASE WHEN s.offered = 0 THEN 0 "
        "ELSE (s.abandoned * 10000) / s.offered END) AS worst_snapshot_bp, "
        "SUM(CASE WHEN s.offered > 0 AND s.abandoned * 10000 >= s.offered * 1000 "
        "THEN 1 ELSE 0 END) AS severe_snapshots, "
        "MAX(s.avg_wait_seconds) AS worst_wait_seconds "
        "FROM service_snapshot s JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name "
        "HAVING SUM(s.offered) > 0 AND SUM(s.abandoned) * 10000 >= SUM(s.offered) * 500 "
        "ORDER BY abandon_bp DESC, q.name"
    ),
    alert=("abandon_bp", 1000),
)

report(
    "service_snapshot_review_backlog",
    "workforce",
    "Unreviewed service snapshots by queue and age",
    (
        "SELECT q.name AS queue, COUNT(*) AS snapshots, "
        "SUM(CASE WHEN s.status = 'captured' THEN 1 ELSE 0 END) AS captured, "
        "SUM(CASE WHEN s.status = 'reviewed' THEN 1 ELSE 0 END) AS reviewed, "
        "SUM(CASE WHEN s.status = 'captured' "
        "AND unixepoch(:as_of) - unixepoch(s.captured_at) >= 604800 "
        "THEN 1 ELSE 0 END) AS stale_over_7d, "
        "MAX(CASE WHEN s.status = 'captured' "
        "THEN (unixepoch(:as_of) - unixepoch(s.captured_at)) / 86400 END) "
        "AS oldest_captured_days "
        "FROM service_snapshot s JOIN queue q ON q.id = s.queue "
        "GROUP BY q.name ORDER BY stale_over_7d DESC, q.name"
    ),
    alert=("stale_over_7d", 0),
)

report(
    "forecast_peak_interval_share",
    "workforce",
    "Peak forecast interval share by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS intervals, "
        "SUM(f.expected_contacts) AS expected, "
        "MAX(f.expected_contacts) AS peak_contacts, "
        "CASE WHEN SUM(f.expected_contacts) = 0 THEN NULL "
        "ELSE (MAX(f.expected_contacts) * 10000) / SUM(f.expected_contacts) END "
        "AS peak_share_bp, "
        "COUNT(DISTINCT f.forecast_date) AS forecast_days, "
        "MIN(f.forecast_date) AS first_date, "
        "MAX(f.forecast_date) AS last_date "
        "FROM forecast f JOIN queue q ON q.id = f.queue "
        "WHERE f.status = 'published' GROUP BY q.name "
        "ORDER BY peak_share_bp DESC, q.name"
    ),
    alert=("peak_share_bp", 5000),
)

report(
    "staffing_plan_status_mix_by_queue",
    "workforce",
    "Staffing plan status mix by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS plans, "
        "SUM(CASE WHEN p.status = 'draft' THEN 1 ELSE 0 END) AS draft, "
        "SUM(CASE WHEN p.status = 'approved' THEN 1 ELSE 0 END) AS approved, "
        "SUM(CASE WHEN p.status = 'executed' THEN 1 ELSE 0 END) AS executed, "
        "SUM(CASE WHEN p.status = 'superseded' THEN 1 ELSE 0 END) AS superseded, "
        "(SUM(CASE WHEN p.status IN ('approved', 'executed') THEN 1 ELSE 0 END) "
        "* 10000) / COUNT(*) AS live_bp, MAX(p.plan_date) AS latest_plan_date "
        "FROM staffing_plan p JOIN queue q ON q.id = p.queue "
        "GROUP BY q.name ORDER BY draft DESC, q.name"
    ),
    alert=("draft", 0),
)

report(
    "roster_staffing_alignment_by_queue_day",
    "workforce",
    "Rostered agents against staffing plan by queue day",
    (
        "SELECT q.name AS queue, r.work_date AS work_date, "
        "COUNT(*) AS rostered, "
        "SUM(CASE WHEN r.status = 'worked' THEN 1 ELSE 0 END) AS worked, "
        "p.required_agents AS required, p.planned_agents AS planned, "
        "COUNT(*) - p.planned_agents AS roster_gap, "
        "CASE WHEN p.planned_agents = 0 THEN NULL "
        "ELSE (COUNT(*) * 10000) / p.planned_agents END AS roster_bp, "
        "p.required_agents - COUNT(*) AS required_shortfall "
        "FROM roster_entry r JOIN queue q ON q.id = r.queue "
        "JOIN staffing_plan p ON p.queue = r.queue AND p.plan_date = r.work_date "
        "WHERE r.status IN ('published', 'worked') "
        "AND p.status IN ('approved', 'executed') "
        "GROUP BY q.name, r.work_date, p.required_agents, p.planned_agents "
        "ORDER BY required_shortfall DESC, q.name, r.work_date"
    ),
    alert=("required_shortfall", 0),
)

report(
    "shift_break_allowance_by_queue",
    "workforce",
    "Planned break allowance inside shifts by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS shifts, "
        "COUNT(DISTINCT s.agent) AS agents, "
        "SUM(s.planned_break_minutes) AS break_minutes, "
        "SUM((unixepoch(s.ends_at) - unixepoch(s.starts_at)) / 60) AS shift_minutes, "
        "CASE WHEN SUM(unixepoch(s.ends_at) - unixepoch(s.starts_at)) = 0 THEN NULL "
        "ELSE (SUM(s.planned_break_minutes) * 60 * 10000) "
        "/ SUM(unixepoch(s.ends_at) - unixepoch(s.starts_at)) END AS break_bp, "
        "SUM(CASE WHEN unixepoch(s.ends_at) - unixepoch(s.starts_at) >= 28800 "
        "THEN 1 ELSE 0 END) AS long_shifts, "
        "(SUM(s.planned_break_minutes) * 100) / COUNT(*) AS avg_break_x100 "
        "FROM shift s JOIN queue q ON q.id = s.queue "
        "WHERE s.status IN ('scheduled', 'in_progress', 'completed') "
        "GROUP BY q.name ORDER BY break_bp DESC, q.name"
    ),
    alert=("long_shifts", 0),
)

report(
    "adherence_shift_linkage_by_kind",
    "workforce",
    "Adherence events linked to a shift by kind",
    (
        "SELECT kind, COUNT(*) AS events, "
        "SUM(CASE WHEN shift IS NOT NULL THEN 1 ELSE 0 END) AS linked, "
        "SUM(CASE WHEN shift IS NULL THEN 1 ELSE 0 END) AS unlinked, "
        "(SUM(CASE WHEN shift IS NOT NULL THEN 1 ELSE 0 END) * 10000) / COUNT(*) "
        "AS linked_bp, SUM(minutes) AS minutes, "
        "SUM(CASE WHEN shift IS NULL THEN minutes ELSE 0 END) AS unlinked_minutes "
        "FROM adherence_event GROUP BY kind "
        "ORDER BY unlinked_minutes DESC, kind"
    ),
    alert=("unlinked_minutes", 0),
)

report(
    "aux_code_headroom_by_code",
    "workforce",
    "Aux code break utilisation against its limit",
    (
        "SELECT x.name AS aux_code, x.category AS category, x.paid AS paid, "
        "x.max_minutes AS max_minutes, COUNT(b.id) AS breaks, "
        "COALESCE(SUM(b.minutes), 0) AS minutes, "
        "CASE WHEN COUNT(b.id) = 0 THEN NULL "
        "ELSE (SUM(b.minutes) * 100) / COUNT(b.id) END AS avg_minutes_x100, "
        "CASE WHEN COUNT(b.id) = 0 OR x.max_minutes = 0 THEN NULL "
        "ELSE (SUM(b.minutes) * 10000) / (COUNT(b.id) * x.max_minutes) END "
        "AS utilisation_bp, "
        "COALESCE(SUM(CASE WHEN b.minutes >= x.max_minutes THEN 1 ELSE 0 END), 0) "
        "AS at_limit "
        "FROM aux_code x LEFT JOIN break_entry b ON b.aux_code = x.id "
        "GROUP BY x.name, x.category, x.paid, x.max_minutes "
        "ORDER BY utilisation_bp DESC, x.name"
    ),
    alert=("at_limit", 0),
)
