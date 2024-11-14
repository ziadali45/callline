"""Report declarations: interactions."""

from callline.reports_engine import report

report(
    "calls_by_queue",
    "interactions",
    "Calls by queue and status",
    (
        "SELECT q.name AS queue, c.status, COUNT(*) AS calls FROM call c JOIN queue "
        "q ON q.id = c.queue GROUP BY q.name, c.status ORDER BY q.name, c.status "
    ),
)

report(
    "abandon_rate",
    "interactions",
    "Abandon rate by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS offered, SUM(CASE WHEN c.status = "
        "'abandoned' THEN 1 ELSE 0 END) AS abandoned FROM call c JOIN queue q ON "
        "q.id = c.queue GROUP BY q.name ORDER BY abandoned DESC "
    ),
    alert=("abandoned", 0),
)

report(
    "tickets_by_agent",
    "interactions",
    "Open tickets by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS tickets FROM ticket t JOIN agent a ON "
        "a.id = t.agent WHERE t.status NOT IN ('resolved','closed') GROUP BY a.name "
        "ORDER BY tickets DESC "
    ),
    alert=("tickets", 20),
)

report(
    "callbacks_due",
    "interactions",
    "Callbacks due by a time",
    (
        "SELECT c.code, q.name AS queue, c.phone_number, c.due_at, c.attempts FROM "
        "callback c JOIN queue q ON q.id = c.queue WHERE c.status IN "
        "('scheduled','due') AND c.due_at <= :until ORDER BY c.due_at "
    ),
    alert=("attempts", 3),
)

