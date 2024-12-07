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
    "forecast_accuracy_inputs",
    "workforce",
    "Forecast against snapshot offered",
    (
        "SELECT q.name AS queue, SUM(f.expected_contacts) AS forecast_contacts FROM "
        "forecast f JOIN queue q ON q.id = f.queue WHERE f.status = 'published' AND "
        "f.forecast_date = :on_date GROUP BY q.name ORDER BY forecast_contacts DESC "
    ),
)

