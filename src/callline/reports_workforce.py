"""Report declarations: workforce."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="forecast_by_queue",
        group="workforce",
        title="Forecast contacts by queue",
        sql=(
            "SELECT q.name AS queue, SUM(f.expected_contacts) AS contacts, "
            "AVG(f.expected_aht_seconds) AS avg_aht FROM forecast f JOIN queue q ON "
            "q.id = f.queue WHERE f.status = 'published' GROUP BY q.name ORDER BY "
            "contacts DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="staffing_gaps",
        group="workforce",
        title="Staffing gaps by queue",
        sql=(
            "SELECT q.name AS queue, p.plan_date, p.required_agents, "
            "p.planned_agents, p.planned_agents - p.required_agents AS gap FROM "
            "staffing_plan p JOIN queue q ON q.id = p.queue WHERE p.status IN "
            "('approved','executed') ORDER BY gap "
        ),
        alert_column="gap",
    )
)

declare(
    ReportSpec(
        name="adherence_by_kind",
        group="workforce",
        title="Adherence events by kind",
        sql=(
            "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes FROM "
            "adherence_event WHERE status = 'confirmed' GROUP BY kind ORDER BY "
            "minutes DESC "
        ),
        alert_column="minutes",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="adherence_by_agent",
        group="workforce",
        title="Adherence minutes by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS events, SUM(e.minutes) AS minutes "
            "FROM adherence_event e JOIN agent a ON a.id = e.agent WHERE e.status = "
            "'confirmed' GROUP BY a.name ORDER BY minutes DESC "
        ),
        alert_column="minutes",
        alert_above=120,
    )
)

declare(
    ReportSpec(
        name="aux_usage",
        group="workforce",
        title="Aux code usage",
        sql=(
            "SELECT x.name AS aux_code, COUNT(b.id) AS breaks, "
            "COALESCE(SUM(b.minutes),0) AS minutes FROM aux_code x LEFT JOIN "
            "break_entry b ON b.aux_code = x.id GROUP BY x.name ORDER BY minutes DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="service_levels",
        group="workforce",
        title="Service snapshots by queue",
        sql=(
            "SELECT q.name AS queue, SUM(s.offered) AS offered, SUM(s.answered) AS "
            "answered, SUM(s.abandoned) AS abandoned, AVG(s.avg_wait_seconds) AS "
            "avg_wait FROM service_snapshot s JOIN queue q ON q.id = s.queue GROUP BY "
            "q.name ORDER BY offered DESC "
        ),
        alert_column="abandoned",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="forecast_accuracy_inputs",
        group="workforce",
        title="Forecast against snapshot offered",
        sql=(
            "SELECT q.name AS queue, SUM(f.expected_contacts) AS forecast_contacts "
            "FROM forecast f JOIN queue q ON q.id = f.queue WHERE f.status = "
            "'published' AND f.forecast_date = :on_date GROUP BY q.name ORDER BY "
            "forecast_contacts DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="breaks_flagged",
        group="workforce",
        title="Flagged breaks by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS flagged, SUM(b.minutes) AS minutes "
            "FROM break_entry b JOIN agent a ON a.id = b.agent WHERE b.status = "
            "'flagged' GROUP BY a.name ORDER BY flagged DESC "
        ),
        alert_column="flagged",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="forecast_variance",
        group="workforce",
        title="Forecast contacts against snapshots",
        sql=(
            "SELECT q.name AS queue, SUM(f.expected_contacts) AS expected, "
            "SUM(s.offered) AS offered FROM forecast f JOIN queue q ON q.id = "
            "f.queue LEFT JOIN service_snapshot s ON s.queue = q.id WHERE "
            "f.status = 'published' GROUP BY q.name ORDER BY expected DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="adherence_exceptions",
        group="workforce",
        title="Adherence events by kind",
        sql=(
            "SELECT kind, COUNT(*) AS events, SUM(minutes) AS minutes FROM "
            "adherence_event GROUP BY kind ORDER BY events DESC "
        ),
        alert_column="events",
        alert_above=50,
    )
)
