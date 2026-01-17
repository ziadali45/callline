"""Interactions second review reports: caller, channel, and survey views.

Handle components stay in seconds; survey averages are scaled by one
hundred so fractional scores remain exact integers.
"""

from callline.reports_engine import report

report(
    "call_disposition_mix_review",
    "interactions",
    "Calls by disposition category",
    (
        "SELECT d.category AS category, COUNT(c.id) AS calls, SUM(c.status = "
        "'completed') AS completed, SUM(c.status = 'abandoned') AS abandoned, "
        "SUM(c.talk_seconds) AS talk_seconds FROM disposition d JOIN call c ON "
        "c.disposition = d.id GROUP BY d.category ORDER BY d.category"
    ),
)

report(
    "interaction_agent_load_review",
    "interactions",
    "Interaction load per agent",
    (
        "SELECT a.code AS agent, COUNT(i.id) AS interactions, SUM(i.status IN "
        "('resolved','closed')) AS resolved, SUM(i.first_response_seconds) AS "
        "response_seconds, COUNT(DISTINCT i.channel) AS channels FROM agent a JOIN "
        "interaction i ON i.agent = a.id GROUP BY a.id ORDER BY interactions DESC, "
        "a.code"
    ),
)

report(
    "callback_agent_backlog_review",
    "interactions",
    "Callback backlog per agent",
    (
        "SELECT a.code AS agent, COUNT(c.id) AS callbacks, SUM(c.status = 'due') AS "
        "due, SUM(c.attempts) AS attempts, MIN(c.due_at) AS earliest_due FROM agent a "
        "JOIN callback c ON c.agent = a.id GROUP BY a.id ORDER BY due DESC, a.code"
    ),
    alert=("due", 2),
)

report(
    "ticket_agent_queue_review",
    "interactions",
    "Tickets per agent and queue",
    (
        "SELECT a.code AS agent, q.code AS queue, COUNT(t.id) AS tickets, "
        "SUM(t.status NOT IN ('resolved','closed')) AS open_tickets, SUM(t.priority = "
        "'urgent') AS urgent FROM ticket t JOIN agent a ON a.id = t.agent JOIN queue "
        "q ON q.id = t.queue GROUP BY a.id, q.id ORDER BY open_tickets DESC, a.code, "
        "q.code"
    ),
)

report(
    "escalation_agent_review",
    "interactions",
    "Escalations raised per agent",
    (
        "SELECT a.code AS agent, COUNT(e.id) AS escalations, SUM(e.status = "
        "'acknowledged') AS acknowledged, MAX(e.level) AS highest_level, "
        "MIN(e.raised_at) AS first_raised FROM agent a JOIN escalation e ON "
        "e.raised_by = a.id GROUP BY a.id ORDER BY escalations DESC, a.code"
    ),
)

report(
    "survey_agent_score_review",
    "interactions",
    "Survey scores per agent",
    (
        "SELECT a.code AS agent, COUNT(s.id) AS responses, SUM(s.score) AS "
        "score_total, SUM(s.score) * 100 / COUNT(s.id) AS avg_score_x100, SUM(s.score "
        ">= 4) AS promoters, SUM(s.score <= 2) AS detractors FROM agent a JOIN "
        "survey_response s ON s.agent = a.id GROUP BY a.id ORDER BY avg_score_x100 "
        "DESC, a.code"
    ),
)
