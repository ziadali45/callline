"""Report declarations: interactions depth views.

Second-order interaction views: disposition call load, channel
queue mix, callback agent load, ticket customer load, escalation
raiser load, survey call load, agent ticket depth, and queue
survey depth.
"""

from callline.reports_engine import report

report(
    "disposition_call_load",
    "interactions",
    "Calls by disposition",
    (
        "SELECT COALESCE(d.name, 'none') AS disposition, COUNT(*) AS calls, "
        "SUM(c.talk_seconds) AS talk_seconds, SUM(c.wait_seconds) AS wait_seconds, "
        "SUM(c.status = 'completed') AS completed FROM call c "
        "LEFT JOIN disposition d ON d.id = c.disposition "
        "GROUP BY disposition ORDER BY disposition"
    ),
)
report(
    "interaction_queue_channel_mix",
    "interactions",
    "Interactions by queue and channel",
    (
        "SELECT q.name AS queue, i.channel AS channel, COUNT(*) AS interactions, "
        "SUM(i.resolved) AS resolved FROM interaction i JOIN queue q ON q.id = i.queue "
        "GROUP BY q.name, i.channel ORDER BY q.name, i.channel"
    ),
)
report(
    "callback_agent_load",
    "interactions",
    "Callbacks by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS callbacks, SUM(b.attempts) AS attempts, "
        "SUM(b.status = 'completed') AS completed, SUM(b.status = 'failed') AS failed "
        "FROM callback b JOIN agent a ON a.id = b.agent GROUP BY a.name ORDER BY a.name"
    ),
    alert=("failed", 1),
)
report(
    "ticket_customer_load",
    "interactions",
    "Tickets by customer",
    (
        "SELECT customer_ref, COUNT(*) AS tickets, "
        "SUM(status IN ('open','assigned','in_progress','waiting')) AS open_tickets, "
        "SUM(priority = 'urgent') AS urgent FROM ticket "
        "GROUP BY customer_ref ORDER BY customer_ref"
    ),
    alert=("urgent", 2),
)
report(
    "escalation_raiser_load",
    "interactions",
    "Escalations by raiser",
    (
        "SELECT a.name AS agent, COUNT(*) AS escalations, MAX(e.level) AS max_level, "
        "SUM(e.status = 'resolved') AS resolved FROM escalation e "
        "JOIN agent a ON a.id = e.raised_by GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "survey_call_load",
    "interactions",
    "Surveys by call presence",
    (
        "SELECT CASE WHEN call IS NULL THEN 'no_call' ELSE 'with_call' END AS linkage, "
        "COUNT(*) AS responses, SUM(score) * 100 / COUNT(*) AS avg_score_x100 "
        "FROM survey_response GROUP BY linkage ORDER BY linkage"
    ),
)
report(
    "agent_ticket_depth",
    "interactions",
    "Ticket depth by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS tickets, "
        "SUM(t.status IN ('resolved','closed')) AS finished, "
        "SUM(t.priority IN ('high','urgent')) AS high_priority FROM ticket t "
        "JOIN agent a ON a.id = t.agent GROUP BY a.name ORDER BY a.name"
    ),
)
report(
    "queue_survey_depth",
    "interactions",
    "Survey depth by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS responses, "
        "SUM(s.score) * 100 / COUNT(*) AS avg_score_x100, SUM(s.score <= 2) AS detractors "
        "FROM survey_response s JOIN call c ON c.id = s.call "
        "JOIN queue q ON q.id = c.queue GROUP BY q.name ORDER BY q.name"
    ),
    alert=("detractors", 2),
)
