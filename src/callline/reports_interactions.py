"""Report declarations: interactions."""

from callline.reports_engine import declare
from callline.specs import ReportSpec

declare(
    ReportSpec(
        name="calls_by_queue",
        group="interactions",
        title="Calls by queue and status",
        sql=(
            "SELECT q.name AS queue, c.status, COUNT(*) AS calls FROM call c JOIN "
            "queue q ON q.id = c.queue GROUP BY q.name, c.status ORDER BY q.name, "
            "c.status "
        ),
    )
)

declare(
    ReportSpec(
        name="abandon_rate",
        group="interactions",
        title="Abandon rate by queue",
        sql=(
            "SELECT q.name AS queue, COUNT(*) AS offered, SUM(CASE WHEN c.status = "
            "'abandoned' THEN 1 ELSE 0 END) AS abandoned FROM call c JOIN queue q ON "
            "q.id = c.queue GROUP BY q.name ORDER BY abandoned DESC "
        ),
        alert_column="abandoned",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="avg_handle_time",
        group="interactions",
        title="Average handle time by queue",
        sql=(
            "SELECT q.name AS queue, AVG(c.talk_seconds + c.wrapup_seconds) AS "
            "avg_handle_seconds, AVG(c.wait_seconds) AS avg_wait_seconds FROM call c "
            "JOIN queue q ON q.id = c.queue WHERE c.status = 'completed' GROUP BY "
            "q.name ORDER BY avg_handle_seconds DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="tickets_by_priority",
        group="interactions",
        title="Open tickets by priority",
        sql=(
            "SELECT priority, COUNT(*) AS tickets FROM ticket WHERE status NOT IN "
            "('resolved','closed') GROUP BY priority ORDER BY tickets DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="tickets_by_agent",
        group="interactions",
        title="Open tickets by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS tickets FROM ticket t JOIN agent a "
            "ON a.id = t.agent WHERE t.status NOT IN ('resolved','closed') GROUP BY "
            "a.name ORDER BY tickets DESC "
        ),
        alert_column="tickets",
        alert_above=20,
    )
)

declare(
    ReportSpec(
        name="callbacks_due",
        group="interactions",
        title="Callbacks due by a time",
        sql=(
            "SELECT c.code, q.name AS queue, c.phone_number, c.due_at, c.attempts "
            "FROM callback c JOIN queue q ON q.id = c.queue WHERE c.status IN "
            "('scheduled','due') AND c.due_at <= :until ORDER BY c.due_at "
        ),
        alert_column="attempts",
        alert_above=3,
    )
)

declare(
    ReportSpec(
        name="survey_scores",
        group="interactions",
        title="Survey score by agent",
        sql=(
            "SELECT a.name AS agent, COUNT(*) AS responses, AVG(s.score) AS avg_score "
            "FROM survey_response s JOIN agent a ON a.id = s.agent GROUP BY a.name "
            "ORDER BY avg_score DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="escalations_open",
        group="interactions",
        title="Open escalations by level",
        sql=(
            "SELECT level, COUNT(*) AS escalations FROM escalation WHERE status != "
            "'resolved' GROUP BY level ORDER BY level "
        ),
        alert_column="escalations",
        alert_above=0,
    )
)

declare(
    ReportSpec(
        name="handle_time_by_queue",
        group="interactions",
        title="Average handle time by queue",
        sql=(
            "SELECT q.name AS queue, COUNT(*) AS calls, AVG(c.talk_seconds + "
            "c.wrapup_seconds) AS avg_handle_seconds FROM call c JOIN queue q ON "
            "q.id = c.queue WHERE c.status = 'completed' GROUP BY q.name ORDER BY "
            "avg_handle_seconds DESC "
        ),
    )
)

declare(
    ReportSpec(
        name="tickets_ageing",
        group="interactions",
        title="Open tickets by priority",
        sql=(
            "SELECT priority, COUNT(*) AS tickets FROM ticket WHERE status NOT IN "
            "('resolved','closed') GROUP BY priority ORDER BY priority "
        ),
        alert_column="tickets",
        alert_above=25,
    )
)
