"""Report declarations: service desk depth over tickets and contacts.

Second-order views the base interaction reports do not give: ageing
bands, breach risk, escalation density, callback debt, survey balance,
and first-response spread. Ratios are integer basis points computed by
cross-multiplication (``part * 10000 / whole``) so figures stay exact;
times arrive as the bound ``:as_of`` parameter, never the wall clock.
"""

from callline.reports_engine import report

report(
    "ticket_ageing_bands",
    "interactions",
    "Open ticket ageing bands by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS open_tickets, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(t.opened_at) < 86400 THEN 1 ELSE 0 END) "
        "AS fresh_under_1d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(t.opened_at) BETWEEN 86400 AND 259199 "
        "THEN 1 ELSE 0 END) AS aged_1_to_3d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(t.opened_at) BETWEEN 259200 AND 604799 "
        "THEN 1 ELSE 0 END) AS aged_3_to_7d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(t.opened_at) >= 604800 THEN 1 ELSE 0 END) "
        "AS aged_over_7d FROM ticket t JOIN queue q ON q.id = t.queue "
        "WHERE t.status NOT IN ('resolved', 'closed') GROUP BY q.name "
        "ORDER BY aged_over_7d DESC, q.name"
    ),
    alert=("aged_over_7d", 0),
)

report(
    "ticket_sla_breach_risk",
    "interactions",
    "Ticket SLA breach risk by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS open_tickets, "
        "SUM(CASE WHEN t.due_at < :as_of THEN 1 ELSE 0 END) AS overdue, "
        "SUM(CASE WHEN t.due_at >= :as_of AND unixepoch(t.due_at) - "
        "unixepoch(:as_of) < 14400 THEN 1 ELSE 0 END) "
        "AS due_within_4h, "
        "SUM(CASE WHEN unixepoch(t.due_at) - "
        "unixepoch(:as_of) BETWEEN 14400 AND 86399 "
        "THEN 1 ELSE 0 END) AS due_within_24h, "
        "SUM(CASE WHEN unixepoch(t.due_at) - "
        "unixepoch(:as_of) >= 86400 THEN 1 ELSE 0 END) "
        "AS due_later, "
        "(SUM(CASE WHEN unixepoch(t.due_at) - "
        "unixepoch(:as_of) < 14400 THEN 1 ELSE 0 END) * 10000) "
        "/ COUNT(*) AS at_risk_bp FROM ticket t JOIN queue q ON q.id = t.queue "
        "WHERE t.status NOT IN ('resolved', 'closed') GROUP BY q.name "
        "ORDER BY at_risk_bp DESC, q.name"
    ),
    alert=("overdue", 0),
)

report(
    "ticket_overdue_by_priority",
    "interactions",
    "Overdue open tickets by priority",
    (
        "SELECT priority, COUNT(*) AS open_tickets, "
        "SUM(CASE WHEN due_at < :as_of THEN 1 ELSE 0 END) AS overdue, "
        "(SUM(CASE WHEN due_at < :as_of THEN 1 ELSE 0 END) * 10000) / COUNT(*) "
        "AS overdue_bp FROM ticket WHERE status NOT IN ('resolved', 'closed') "
        "GROUP BY priority ORDER BY overdue_bp DESC, priority"
    ),
    alert=("overdue", 0),
)

report(
    "ticket_waiting_queues",
    "interactions",
    "Waiting and in-progress tickets by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS active_tickets, "
        "SUM(CASE WHEN t.status = 'waiting' THEN 1 ELSE 0 END) AS waiting, "
        "SUM(CASE WHEN t.status = 'in_progress' THEN 1 ELSE 0 END) AS in_progress, "
        "SUM(CASE WHEN t.status = 'open' THEN 1 ELSE 0 END) AS untouched, "
        "(SUM(CASE WHEN t.status = 'waiting' THEN 1 ELSE 0 END) * 10000) / COUNT(*) "
        "AS waiting_bp FROM ticket t JOIN queue q ON q.id = t.queue "
        "WHERE t.status IN ('open', 'assigned', 'in_progress', 'waiting') "
        "GROUP BY q.name ORDER BY waiting_bp DESC, q.name"
    ),
    alert=("waiting", 5),
)

report(
    "ticket_unassigned_queues",
    "interactions",
    "Unassigned open tickets by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS unassigned, "
        "SUM(CASE WHEN t.priority IN ('high', 'urgent') THEN 1 ELSE 0 END) "
        "AS urgent_unassigned, "
        "MAX((unixepoch(:as_of) - "
        "unixepoch(t.opened_at)) / 3600) AS oldest_age_hours "
        "FROM ticket t JOIN queue q ON q.id = t.queue "
        "WHERE t.agent IS NULL AND t.status NOT IN ('resolved', 'closed') "
        "GROUP BY q.name ORDER BY urgent_unassigned DESC, q.name"
    ),
    alert=("urgent_unassigned", 0),
)

report(
    "ticket_resolution_by_priority",
    "interactions",
    "Ticket resolution share by priority",
    (
        "SELECT priority, COUNT(*) AS tickets, "
        "SUM(CASE WHEN status IN ('resolved', 'closed') THEN 1 ELSE 0 END) AS finished, "
        "SUM(CASE WHEN status NOT IN ('resolved', 'closed') THEN 1 ELSE 0 END) AS open_tickets, "
        "(SUM(CASE WHEN status IN ('resolved', 'closed') THEN 1 ELSE 0 END) * 10000) "
        "/ COUNT(*) AS finished_bp FROM ticket GROUP BY priority "
        "ORDER BY finished_bp DESC, priority"
    ),
)

report(
    "ticket_reopen_risk_queues",
    "interactions",
    "Finished tickets with open escalations by queue",
    (
        "SELECT q.name AS queue, COUNT(DISTINCT t.id) AS finished_tickets, "
        "COUNT(DISTINCT CASE WHEN e.id IS NOT NULL THEN t.id END) AS reopen_risk, "
        "COUNT(e.id) AS open_escalations, "
        "(COUNT(DISTINCT CASE WHEN e.id IS NOT NULL THEN t.id END) * 10000) "
        "/ COUNT(DISTINCT t.id) AS reopen_risk_bp FROM ticket t "
        "JOIN queue q ON q.id = t.queue LEFT JOIN escalation e ON e.ticket = t.id "
        "AND e.status != 'resolved' WHERE t.status IN ('resolved', 'closed') "
        "GROUP BY q.name ORDER BY reopen_risk DESC, q.name"
    ),
    alert=("reopen_risk", 0),
)

report(
    "escalation_load_by_agent",
    "interactions",
    "Escalation load by raising agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS raised, "
        "SUM(CASE WHEN e.status != 'resolved' THEN 1 ELSE 0 END) AS open_escalations, "
        "SUM(CASE WHEN e.status != 'resolved' AND e.level = 3 THEN 1 ELSE 0 END) "
        "AS level3_open, "
        "SUM(CASE WHEN e.status = 'resolved' THEN 1 ELSE 0 END) AS resolved "
        "FROM escalation e JOIN agent a ON a.id = e.raised_by GROUP BY a.name "
        "ORDER BY open_escalations DESC, a.name"
    ),
    alert=("level3_open", 0),
)

report(
    "escalation_ageing_bands",
    "interactions",
    "Open escalation ageing bands by level",
    (
        "SELECT level, COUNT(*) AS open_escalations, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(raised_at) < 86400 THEN 1 ELSE 0 END) "
        "AS fresh_under_1d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(raised_at) BETWEEN 86400 AND 259199 "
        "THEN 1 ELSE 0 END) AS aged_1_to_3d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(raised_at) >= 259200 THEN 1 ELSE 0 END) "
        "AS aged_over_3d FROM escalation WHERE status != 'resolved' "
        "GROUP BY level ORDER BY level"
    ),
    alert=("aged_over_3d", 0),
)

report(
    "escalation_density_by_queue",
    "interactions",
    "Escalations per hundred tickets by queue",
    (
        "SELECT q.name AS queue, COUNT(DISTINCT t.id) AS tickets, "
        "COUNT(DISTINCT CASE WHEN e.id IS NOT NULL THEN t.id END) AS escalated_tickets, "
        "COUNT(e.id) AS escalations, (COUNT(e.id) * 100) / COUNT(DISTINCT t.id) "
        "AS escalations_per_100 FROM ticket t JOIN queue q ON q.id = t.queue "
        "LEFT JOIN escalation e ON e.ticket = t.id GROUP BY q.name "
        "ORDER BY escalations_per_100 DESC, q.name"
    ),
    alert=("escalations_per_100", 50),
)
