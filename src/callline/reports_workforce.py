"""Report declarations: workforce."""

from callline.reports_engine import report

report(
    "forecast_by_queue",
    "workforce",
    "Forecast contacts by queue",
    (
        "SELECT q.name AS queue, SUM(f.expected_contacts) AS contacts, "
        "AVG(f.expected_aht_seconds) AS avg_aht FROM forecast f JOIN queue q ON "
        "q.id = f.queue WHERE f.status = 'published' GROUP BY q.name ORDER BY "
        "contacts DESC "
    ),
)

report(
    "staffing_gaps",
    "workforce",
    "Staffing gaps by queue",
    (
        "SELECT q.name AS queue, p.plan_date, p.required_agents, p.planned_agents, "
        "p.planned_agents - p.required_agents AS gap FROM staffing_plan p JOIN "
        "queue q ON q.id = p.queue WHERE p.status IN ('approved','executed') ORDER "
        "BY gap "
    ),
)

report(
    "adherence_by_kind",
    "workforce",
    "Adherence events by kind",
    (
        "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes FROM "
        "adherence_event WHERE status = 'confirmed' GROUP BY kind ORDER BY minutes "
        "DESC "
    ),
    alert=("minutes", 0),
)

report(
    "adherence_by_agent",
    "workforce",
    "Adherence minutes by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS events, SUM(e.minutes) AS minutes FROM "
        "adherence_event e JOIN agent a ON a.id = e.agent WHERE e.status = "
        "'confirmed' GROUP BY a.name ORDER BY minutes DESC "
    ),
    alert=("minutes", 120),
)

report(
    "aux_usage",
    "workforce",
    "Aux code usage",
    (
        "SELECT x.name AS aux_code, COUNT(b.id) AS breaks, "
        "COALESCE(SUM(b.minutes),0) AS minutes FROM aux_code x LEFT JOIN "
        "break_entry b ON b.aux_code = x.id GROUP BY x.name ORDER BY minutes DESC "
    ),
)

report(
    "service_levels",
    "workforce",
    "Service snapshots by queue",
    (
        "SELECT q.name AS queue, SUM(s.offered) AS offered, SUM(s.answered) AS "
        "answered, SUM(s.abandoned) AS abandoned, AVG(s.avg_wait_seconds) AS "
        "avg_wait FROM service_snapshot s JOIN queue q ON q.id = s.queue GROUP BY "
        "q.name ORDER BY offered DESC "
    ),
    alert=("abandoned", 0),
)

report(
    "forecast_accuracy_inputs",
    "workforce",
    "Forecast against snapshot offered",
    (
        "SELECT q.name AS queue, SUM(f.expected_contacts) AS forecast_contacts FROM "
        "forecast f JOIN queue q ON q.id = f.queue WHERE f.status = 'published' AND "
        "f.forecast_date = :on_date GROUP BY q.name ORDER BY forecast_contacts DESC "
    ),
)

report(
    "breaks_flagged",
    "workforce",
    "Flagged breaks by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS flagged, SUM(b.minutes) AS minutes "
        "FROM break_entry b JOIN agent a ON a.id = b.agent WHERE b.status = "
        "'flagged' GROUP BY a.name ORDER BY flagged DESC "
    ),
    alert=("flagged", 0),
)

report(
    "forecast_variance",
    "workforce",
    "Forecast contacts against snapshots",
    (
        "SELECT q.name AS queue, SUM(f.expected_contacts) AS expected, "
        "SUM(s.offered) AS offered FROM forecast f JOIN queue q ON q.id = f.queue "
        "LEFT JOIN service_snapshot s ON s.queue = q.id WHERE f.status = "
        "'published' GROUP BY q.name ORDER BY expected DESC "
    ),
)

report(
    "adherence_exceptions",
    "workforce",
    "Adherence events by kind",
    (
        "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes FROM "
        "adherence_event GROUP BY kind ORDER BY events DESC "
    ),
    alert=("events", 50),
)
