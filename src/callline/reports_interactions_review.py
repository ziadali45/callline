"""Interactions review reports: handle time, backlog, satisfaction.

Handle time sums wait, talk, and wrap-up seconds for completed calls;
backlog ages derive from due stamps against the caller as-of date.
"""

from callline.reports_engine import report

report(
    "call_handle_time_review",
    "interactions",
    "Completed-call handle time per queue",
    (
        "SELECT q.code AS queue, COUNT(c.id) AS completed_calls, SUM(c.wait_seconds) "
        "AS wait_seconds, SUM(c.talk_seconds) AS talk_seconds, SUM(c.wrapup_seconds) "
        "AS wrapup_seconds, SUM(c.wait_seconds + c.talk_seconds + c.wrapup_seconds) "
        "AS handle_seconds, SUM(c.wait_seconds + c.talk_seconds + c.wrapup_seconds) / "
        "COUNT(c.id) AS avg_handle_seconds FROM queue q JOIN call c ON c.queue = q.id "
        "AND c.status = 'completed' GROUP BY q.id ORDER BY q.code"
    ),
)

report(
    "call_outcome_mix_review",
    "interactions",
    "Call outcome mix per queue",
    (
        "SELECT q.code AS queue, c.status AS status, COUNT(*) AS calls, "
        "COUNT(DISTINCT c.agent) AS agents, SUM(c.talk_seconds) AS talk_seconds, "
        "MAX(c.wait_seconds) AS longest_wait FROM call c JOIN queue q ON q.id = "
        "c.queue GROUP BY q.id, c.status ORDER BY q.code, c.status"
    ),
)

report(
    "interaction_channel_review",
    "interactions",
    "Interaction volume and first response by channel",
    (
        "SELECT channel, COUNT(*) AS interactions, SUM(status IN "
        "('resolved','closed')) AS resolved, SUM(resolved) AS flagged_resolved, "
        "SUM(first_response_seconds) AS response_seconds, SUM(first_response_seconds) "
        "/ COUNT(*) AS avg_response_seconds, MAX(first_response_seconds) AS "
        "slowest_response FROM interaction GROUP BY channel ORDER BY channel"
    ),
)

report(
    "callback_backlog_review",
    "interactions",
    "Callback backlog by due horizon",
    (
        "SELECT CASE WHEN date(due_at) < :as_of THEN 'overdue' WHEN date(due_at) = "
        ":as_of THEN 'today' WHEN date(due_at) <= date(:as_of, '+7 days') THEN "
        "'within_week' ELSE 'later' END AS horizon, COUNT(*) AS callbacks, "
        "SUM(attempts) AS attempts, MAX(attempts) AS most_attempts, MIN(due_at) AS "
        "earliest_due FROM callback WHERE status IN ('scheduled','due') GROUP BY "
        "horizon ORDER BY earliest_due"
    ),
)

report(
    "ticket_priority_backlog_review",
    "interactions",
    "Open ticket backlog by priority",
    (
        "SELECT priority, COUNT(*) AS tickets, SUM(date(due_at) < :as_of) AS overdue, "
        "COUNT(DISTINCT queue) AS queues, COUNT(DISTINCT agent) AS agents, "
        "MIN(due_at) AS earliest_due FROM ticket WHERE status NOT IN "
        "('resolved','closed') GROUP BY priority ORDER BY earliest_due"
    ),
    alert=("overdue", 0),
)

report(
    "escalation_level_review",
    "interactions",
    "Escalations by level and status",
    (
        "SELECT level, status, COUNT(*) AS escalations, COUNT(DISTINCT ticket) AS "
        "tickets, COUNT(DISTINCT raised_by) AS raisers, MIN(raised_at) AS "
        "first_raised FROM escalation GROUP BY level, status ORDER BY level, status"
    ),
)

report(
    "survey_score_review",
    "interactions",
    "Survey satisfaction per agent",
    (
        "SELECT a.code AS agent, COUNT(s.id) AS responses, SUM(s.score) AS "
        "score_total, SUM(s.score) * 100 / COUNT(s.id) AS avg_score_x100, SUM(s.score "
        ">= 4) AS promoters, SUM(s.score <= 2) AS detractors, MIN(s.score) AS "
        "lowest_score FROM agent a JOIN survey_response s ON s.agent = a.id GROUP BY "
        "a.id ORDER BY avg_score_x100 DESC, a.code"
    ),
)

report(
    "agent_interaction_load_review",
    "interactions",
    "Interaction load per agent across calls tickets and callbacks",
    (
        "SELECT a.code AS agent, a.name AS name, (SELECT COUNT(*) FROM call c WHERE "
        "c.agent = a.id AND c.status = 'completed') AS completed_calls, (SELECT "
        "COALESCE(SUM(c.talk_seconds), 0) FROM call c WHERE c.agent = a.id AND "
        "c.status = 'completed') AS talk_seconds, (SELECT COUNT(*) FROM ticket t "
        "WHERE t.agent = a.id AND t.status NOT IN ('resolved','closed')) AS "
        "open_tickets, (SELECT COUNT(*) FROM callback b WHERE b.agent = a.id AND "
        "b.status IN ('scheduled','due')) AS pending_callbacks, (SELECT COUNT(*) FROM "
        "interaction i WHERE i.agent = a.id AND i.status IN ('open','pending')) AS "
        "open_interactions FROM agent a WHERE a.status = 'active' ORDER BY a.code"
    ),
)
