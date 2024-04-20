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
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', t.opened_at) AS INTEGER) < 86400 THEN 1 ELSE 0 END) "
        "AS fresh_under_1d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', t.opened_at) AS INTEGER) BETWEEN 86400 AND 259199 "
        "THEN 1 ELSE 0 END) AS aged_1_to_3d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', t.opened_at) AS INTEGER) BETWEEN 259200 AND 604799 "
        "THEN 1 ELSE 0 END) AS aged_3_to_7d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', t.opened_at) AS INTEGER) >= 604800 THEN 1 ELSE 0 END) "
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
        "SUM(CASE WHEN t.due_at >= :as_of AND CAST(strftime('%s', t.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) < 14400 THEN 1 ELSE 0 END) "
        "AS due_within_4h, "
        "SUM(CASE WHEN CAST(strftime('%s', t.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) BETWEEN 14400 AND 86399 "
        "THEN 1 ELSE 0 END) AS due_within_24h, "
        "SUM(CASE WHEN CAST(strftime('%s', t.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) >= 86400 THEN 1 ELSE 0 END) "
        "AS due_later, "
        "(SUM(CASE WHEN CAST(strftime('%s', t.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) < 14400 THEN 1 ELSE 0 END) * 10000) "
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
        "MAX((CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', t.opened_at) AS INTEGER)) / 3600) AS oldest_age_hours "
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
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', raised_at) AS INTEGER) < 86400 THEN 1 ELSE 0 END) "
        "AS fresh_under_1d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', raised_at) AS INTEGER) BETWEEN 86400 AND 259199 "
        "THEN 1 ELSE 0 END) AS aged_1_to_3d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', raised_at) AS INTEGER) >= 259200 THEN 1 ELSE 0 END) "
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

report(
    "callback_backlog_age",
    "interactions",
    "Callback backlog by age band and queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS pending, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', c.due_at) AS INTEGER) >= 86400 THEN 1 ELSE 0 END) "
        "AS overdue_over_1d, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', c.due_at) AS INTEGER) BETWEEN 1 AND 86399 "
        "THEN 1 ELSE 0 END) AS overdue_under_1d, "
        "SUM(CASE WHEN CAST(strftime('%s', c.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) BETWEEN 0 AND 86399 "
        "THEN 1 ELSE 0 END) AS due_within_1d, "
        "SUM(CASE WHEN CAST(strftime('%s', c.due_at) AS INTEGER) - "
        "CAST(strftime('%s', :as_of) AS INTEGER) >= 86400 THEN 1 ELSE 0 END) "
        "AS due_later FROM callback c JOIN queue q ON q.id = c.queue "
        "WHERE c.status IN ('scheduled', 'due') GROUP BY q.name "
        "ORDER BY overdue_over_1d DESC, q.name"
    ),
    alert=("overdue_over_1d", 0),
)

report(
    "callback_attempt_debt",
    "interactions",
    "Callback attempt debt by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS pending, SUM(c.attempts) AS attempts_total, "
        "SUM(CASE WHEN c.attempts = 0 THEN 1 ELSE 0 END) AS untouched, "
        "SUM(CASE WHEN c.attempts >= 4 THEN 1 ELSE 0 END) AS near_exhaustion, "
        "(SUM(c.attempts) * 100) / COUNT(*) AS avg_attempts_x100 "
        "FROM callback c JOIN queue q ON q.id = c.queue "
        "WHERE c.status IN ('scheduled', 'due') GROUP BY q.name "
        "ORDER BY near_exhaustion DESC, q.name"
    ),
    alert=("near_exhaustion", 0),
)

report(
    "survey_promoter_detractor_by_agent",
    "interactions",
    "Survey promoters and detractors by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS responses, "
        "SUM(CASE WHEN s.score = 5 THEN 1 ELSE 0 END) AS promoters, "
        "SUM(CASE WHEN s.score = 4 THEN 1 ELSE 0 END) AS passives, "
        "SUM(CASE WHEN s.score <= 3 THEN 1 ELSE 0 END) AS detractors, "
        "((SUM(CASE WHEN s.score = 5 THEN 1 ELSE 0 END) - "
        "SUM(CASE WHEN s.score <= 3 THEN 1 ELSE 0 END)) * 10000) / COUNT(*) AS net_bp "
        "FROM survey_response s JOIN agent a ON a.id = s.agent GROUP BY a.name "
        "ORDER BY net_bp DESC, a.name"
    ),
    alert=("detractors", 2),
)

report(
    "survey_score_bands",
    "interactions",
    "Survey responses by score band",
    (
        "SELECT score, COUNT(*) AS responses, "
        "(COUNT(*) * 10000) / (SELECT COUNT(*) FROM survey_response) AS share_bp, "
        "SUM(CASE WHEN status = 'actioned' THEN 1 ELSE 0 END) AS actioned "
        "FROM survey_response GROUP BY score ORDER BY score DESC"
    ),
)

report(
    "survey_unactioned_by_agent",
    "interactions",
    "Unactioned survey responses by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS unactioned, "
        "SUM(CASE WHEN s.status = 'received' THEN 1 ELSE 0 END) AS unreviewed, "
        "SUM(CASE WHEN CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', s.received_at) AS INTEGER) >= 604800 THEN 1 ELSE 0 END) "
        "AS stale_over_7d, "
        "MAX((CAST(strftime('%s', :as_of) AS INTEGER) - "
        "CAST(strftime('%s', s.received_at) AS INTEGER)) / 3600) AS oldest_age_hours "
        "FROM survey_response s JOIN agent a ON a.id = s.agent "
        "WHERE s.status != 'actioned' GROUP BY a.name "
        "ORDER BY stale_over_7d DESC, a.name"
    ),
    alert=("stale_over_7d", 0),
)

report(
    "first_response_bands_by_channel",
    "interactions",
    "First response bands by channel",
    (
        "SELECT channel, COUNT(*) AS interactions, "
        "SUM(CASE WHEN first_response_seconds IS NOT NULL THEN 1 ELSE 0 END) AS answered, "
        "SUM(CASE WHEN first_response_seconds <= 60 THEN 1 ELSE 0 END) AS within_60s, "
        "SUM(CASE WHEN first_response_seconds BETWEEN 61 AND 300 THEN 1 ELSE 0 END) "
        "AS within_300s, "
        "SUM(CASE WHEN first_response_seconds > 300 THEN 1 ELSE 0 END) AS over_300s, "
        "SUM(CASE WHEN first_response_seconds IS NULL THEN 1 ELSE 0 END) AS unanswered, "
        "(SUM(CASE WHEN first_response_seconds <= 60 THEN 1 ELSE 0 END) * 10000) "
        "/ COUNT(*) AS within_60s_bp FROM interaction GROUP BY channel "
        "ORDER BY within_60s_bp DESC, channel"
    ),
    alert=("over_300s", 0),
)

report(
    "first_response_by_queue",
    "interactions",
    "First response totals by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS interactions, "
        "SUM(CASE WHEN i.first_response_seconds IS NOT NULL THEN 1 ELSE 0 END) AS answered, "
        "COALESCE(SUM(i.first_response_seconds), 0) AS total_seconds, "
        "CASE WHEN SUM(CASE WHEN i.first_response_seconds IS NOT NULL THEN 1 ELSE 0 END) = 0 "
        "THEN NULL ELSE (COALESCE(SUM(i.first_response_seconds), 0) * 100) / "
        "SUM(CASE WHEN i.first_response_seconds IS NOT NULL THEN 1 ELSE 0 END) END "
        "AS avg_seconds_x100, MAX(i.first_response_seconds) AS slowest_seconds "
        "FROM interaction i JOIN queue q ON q.id = i.queue GROUP BY q.name "
        "ORDER BY interactions DESC, q.name"
    ),
)

report(
    "interaction_resolution_by_channel",
    "interactions",
    "Interaction resolution by channel",
    (
        "SELECT channel, COUNT(*) AS interactions, SUM(resolved) AS resolved_flag, "
        "SUM(CASE WHEN status IN ('resolved', 'closed') THEN 1 ELSE 0 END) AS finished, "
        "SUM(CASE WHEN status IN ('open', 'pending') THEN 1 ELSE 0 END) AS still_open, "
        "(SUM(CASE WHEN status IN ('resolved', 'closed') THEN 1 ELSE 0 END) * 10000) "
        "/ COUNT(*) AS finished_bp FROM interaction GROUP BY channel "
        "ORDER BY finished_bp DESC, channel"
    ),
)

report(
    "agent_ticket_call_load",
    "interactions",
    "Agent open ticket load against completed calls",
    (
        "SELECT a.name AS agent, COALESCE(t.open_tickets, 0) AS open_tickets, "
        "COALESCE(t.urgent_open, 0) AS urgent_open, "
        "COALESCE(c.completed_calls, 0) AS completed_calls, "
        "COALESCE(c.talk_seconds, 0) AS talk_seconds, "
        "CASE WHEN COALESCE(c.completed_calls, 0) = 0 THEN NULL "
        "ELSE (COALESCE(t.open_tickets, 0) * 1000) / c.completed_calls END "
        "AS tickets_per_10_calls_x100 FROM agent a "
        "LEFT JOIN (SELECT agent, COUNT(*) AS open_tickets, "
        "SUM(CASE WHEN priority = 'urgent' THEN 1 ELSE 0 END) AS urgent_open "
        "FROM ticket WHERE agent IS NOT NULL AND status NOT IN ('resolved', 'closed') "
        "GROUP BY agent) t ON t.agent = a.id "
        "LEFT JOIN (SELECT agent, COUNT(*) AS completed_calls, SUM(talk_seconds) "
        "AS talk_seconds FROM call WHERE agent IS NOT NULL AND status = 'completed' "
        "GROUP BY agent) c ON c.agent = a.id "
        "WHERE t.agent IS NOT NULL OR c.agent IS NOT NULL "
        "ORDER BY open_tickets DESC, a.name"
    ),
    alert=("open_tickets", 20),
)

report(
    "disposition_callback_debt_by_queue",
    "interactions",
    "Callback-owing dispositions against pending callbacks by queue",
    (
        "SELECT q.name AS queue, "
        "SUM(CASE WHEN d.requires_callback = 1 THEN 1 ELSE 0 END) AS owing_calls, "
        "SUM(CASE WHEN d.counts_as_sale = 1 THEN 1 ELSE 0 END) AS sale_calls, "
        "COALESCE(p.pending_callbacks, 0) AS pending_callbacks, "
        "SUM(CASE WHEN d.requires_callback = 1 THEN 1 ELSE 0 END) - "
        "COALESCE(p.pending_callbacks, 0) AS debt_gap FROM queue q "
        "LEFT JOIN call c ON c.queue = q.id AND c.status = 'completed' "
        "LEFT JOIN disposition d ON d.id = c.disposition "
        "LEFT JOIN (SELECT queue, COUNT(*) AS pending_callbacks FROM callback "
        "WHERE status IN ('scheduled', 'due') GROUP BY queue) p ON p.queue = q.id "
        "GROUP BY q.name HAVING owing_calls > 0 OR pending_callbacks > 0 "
        "ORDER BY debt_gap DESC, q.name"
    ),
    alert=("debt_gap", 0),
)
