"""Report declarations: interactions insight depth.

Second-order interaction views: call wait bands, channel resolution,
callback attempt load, ticket priority ageing, escalation level mix,
survey score bands, agent contact depth, and queue contact mix.
Shares are basis points; averages are integer hundredths.
"""

from callline.reports_engine import report

report(
    "call_wait_bands_by_queue",
    "interactions",
    "Call wait bands by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS calls, "
        "SUM(c.wait_seconds < 20) AS under_20, "
        "SUM(c.wait_seconds BETWEEN 20 AND 60) AS wait_20_60, "
        "SUM(c.wait_seconds > 60) AS over_60, "
        "SUM(c.wait_seconds) * 100 / COUNT(*) AS avg_wait_x100, "
        "MAX(c.wait_seconds) AS max_wait, SUM(c.status = 'abandoned') AS abandoned, "
        "SUM(c.status = 'completed') AS completed "
        "FROM call c JOIN queue q ON q.id = c.queue GROUP BY q.name ORDER BY q.name"
    ),
    alert=("over_60", 2),
)

report(
    "interaction_channel_resolution",
    "interactions",
    "Interaction resolution by channel",
    (
        "SELECT channel, COUNT(*) AS interactions, SUM(resolved) AS resolved, "
        "SUM(status = 'open') AS open_items, SUM(status = 'pending') AS pending, "
        "SUM(status = 'closed') AS closed, "
        "SUM(resolved) * 10000 / COUNT(*) AS resolved_bp, "
        "COALESCE(SUM(first_response_seconds) * 100 / NULLIF(COUNT(first_response_seconds), 0), 0) "
        "AS avg_first_response_x100, COUNT(DISTINCT queue) AS queues "
        "FROM interaction GROUP BY channel ORDER BY channel"
    ),
    alert=("open_items", 5),
)

report(
    "callback_attempt_load_by_queue",
    "interactions",
    "Callback attempt load by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS callbacks, SUM(c.attempts) AS attempts, "
        "SUM(c.attempts) * 100 / COUNT(*) AS avg_attempts_x100, "
        "MAX(c.attempts) AS max_attempts, SUM(c.status = 'due') AS due, "
        "SUM(c.status = 'completed') AS completed, SUM(c.status = 'failed') AS failed, "
        "SUM(c.attempts >= 4) AS high_attempt "
        "FROM callback c JOIN queue q ON q.id = c.queue GROUP BY q.name ORDER BY q.name"
    ),
    alert=("high_attempt", 1),
)

report(
    "ticket_priority_ageing_mix",
    "interactions",
    "Ticket ageing mix by priority",
    (
        "SELECT priority, COUNT(*) AS tickets, "
        "SUM(status IN ('open','assigned','in_progress','waiting')) AS open_tickets, "
        "SUM(status = 'resolved') AS resolved, SUM(status = 'closed') AS closed, "
        "SUM(agent IS NULL) AS unassigned, COUNT(DISTINCT queue) AS queues, "
        "COUNT(DISTINCT customer_ref) AS customers, "
        "SUM(status IN ('resolved','closed')) * 10000 / COUNT(*) AS finished_bp "
        "FROM ticket GROUP BY priority ORDER BY priority"
    ),
    alert=("unassigned", 3),
)

report(
    "escalation_level_mix",
    "interactions",
    "Escalations by level",
    (
        "SELECT level, COUNT(*) AS escalations, SUM(status = 'raised') AS raised, "
        "SUM(status = 'acknowledged') AS acknowledged, "
        "SUM(status = 'resolved') AS resolved, COUNT(DISTINCT ticket) AS tickets, "
        "COUNT(DISTINCT raised_by) AS raisers, "
        "SUM(status = 'resolved') * 10000 / COUNT(*) AS resolved_bp "
        "FROM escalation GROUP BY level ORDER BY level"
    ),
    alert=("raised", 2),
)

report(
    "survey_score_bands_by_agent",
    "interactions",
    "Survey score bands by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS responses, "
        "SUM(s.score >= 4) AS promoters, SUM(s.score = 3) AS passives, "
        "SUM(s.score <= 2) AS detractors, SUM(s.score) * 100 / COUNT(*) AS avg_score_x100, "
        "SUM(s.status = 'actioned') AS actioned, SUM(s.call IS NOT NULL) AS with_call "
        "FROM survey_response s JOIN agent a ON a.id = s.agent "
        "GROUP BY a.name ORDER BY a.name"
    ),
    alert=("detractors", 2),
)

report(
    "agent_contact_depth",
    "interactions",
    "Contact depth by agent",
    (
        "SELECT a.name AS agent, "
        "(SELECT COUNT(*) FROM call c WHERE c.agent = a.id) AS calls, "
        "(SELECT COUNT(*) FROM interaction i WHERE i.agent = a.id) AS interactions, "
        "(SELECT COUNT(*) FROM ticket t WHERE t.agent = a.id) AS tickets, "
        "(SELECT COUNT(*) FROM callback b WHERE b.agent = a.id) AS callbacks, "
        "(SELECT COUNT(*) FROM survey_response s WHERE s.agent = a.id) AS surveys "
        "FROM agent a WHERE EXISTS (SELECT 1 FROM call c WHERE c.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM interaction i WHERE i.agent = a.id) "
        "OR EXISTS (SELECT 1 FROM ticket t WHERE t.agent = a.id) "
        "ORDER BY a.name"
    ),
)

report(
    "queue_contact_mix",
    "interactions",
    "Contact mix by queue",
    (
        "SELECT q.name AS queue, "
        "(SELECT COUNT(*) FROM call c WHERE c.queue = q.id) AS calls, "
        "(SELECT COUNT(*) FROM interaction i WHERE i.queue = q.id) AS interactions, "
        "(SELECT COUNT(*) FROM ticket t WHERE t.queue = q.id) AS tickets, "
        "(SELECT COUNT(*) FROM callback b WHERE b.queue = q.id) AS callbacks, "
        "(SELECT COUNT(*) FROM call c WHERE c.queue = q.id AND c.status = 'abandoned') "
        "AS abandoned_calls FROM queue q "
        "WHERE EXISTS (SELECT 1 FROM call c WHERE c.queue = q.id) "
        "OR EXISTS (SELECT 1 FROM ticket t WHERE t.queue = q.id) ORDER BY q.name"
    ),
    alert=("abandoned_calls", 2),
)
