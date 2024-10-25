"""Interactions contact reports: survey response and escalation reasons.

Response rate is linked survey responses over completed calls, so an
unlinked response never inflates it; unlinked responses are counted
apart. Escalation reasons group the free-text reason exactly as raised.
Ratios are integer basis points and ages are ``unixepoch`` differences
against the bound ``:as_of``.
"""

from callline.reports_engine import report

report(
    "callback_agent_promise_load",
    "interactions",
    "Callback promise keeping by assigned agent",
    (
        "SELECT COALESCE(a.name, 'unassigned') AS agent, COUNT(*) AS promises, "
        "SUM(c.status = 'completed') AS completed, SUM(c.status = 'failed') AS failed, "
        "SUM(c.status = 'cancelled') AS cancelled, SUM(c.status IN ('scheduled','due') "
        "AND c.due_at < :as_of) AS open_overdue, SUM(c.status IN ('scheduled','due') AND "
        "c.due_at >= :as_of) AS open_not_due, SUM(c.status = 'completed') * 10000 / "
        "MAX(SUM(c.status IN ('completed','failed')) + SUM(c.status IN ('scheduled',"
        "'due') AND c.due_at < :as_of), 1) AS kept_bp, SUM(c.attempts) AS attempts_total "
        "FROM callback c LEFT JOIN agent a ON a.id = c.agent GROUP BY a.id, a.name ORDER "
        "BY open_overdue DESC, kept_bp, agent"
    ),
    alert=("open_overdue", 0),
)

report(
    "survey_response_rate_by_queue",
    "interactions",
    "Survey response rate against completed calls by queue",
    (
        "SELECT q.name AS queue, COUNT(DISTINCT c.id) AS completed_calls, COUNT(s.id) AS "
        "responses, COUNT(s.id) * 10000 / COUNT(DISTINCT c.id) AS response_bp, "
        "COUNT(DISTINCT c.id) - COUNT(s.id) AS without_response, COALESCE(SUM(s.score), "
        "0) * 100 / MAX(COUNT(s.id), 1) AS avg_score_x100, COALESCE(SUM(s.score = 5), 0) "
        "AS promoters, COALESCE(SUM(s.score <= 2), 0) AS detractors FROM call c JOIN "
        "queue q ON q.id = c.queue LEFT JOIN survey_response s ON s.call = c.id WHERE "
        "c.status = 'completed' GROUP BY q.name ORDER BY response_bp, q.name"
    ),
    alert=("detractors", 0),
)

report(
    "survey_response_rate_by_agent",
    "interactions",
    "Survey response rate against completed calls by agent",
    (
        "SELECT a.name AS agent, COALESCE(c.completed_calls, 0) AS completed_calls, "
        "COALESCE(s.linked, 0) AS linked_responses, COALESCE(s.unlinked, 0) AS "
        "unlinked_responses, COALESCE(s.linked, 0) * 10000 / MAX(COALESCE(c."
        "completed_calls, 0), 1) AS response_bp, COALESCE(s.score_total, 0) * 100 / "
        "MAX(COALESCE(s.linked, 0) + COALESCE(s.unlinked, 0), 1) AS avg_score_x100, "
        "COALESCE(s.promoters, 0) AS promoters, COALESCE(s."
        "detractors, 0) AS detractors FROM agent a LEFT JOIN (SELECT agent, COUNT(*) AS "
        "completed_calls FROM call WHERE status = 'completed' AND agent IS NOT NULL "
        "GROUP BY agent) c ON c.agent = a.id LEFT JOIN (SELECT agent, SUM(call IS NOT "
        "NULL) AS linked, SUM(call IS NULL) AS unlinked, SUM(score) AS score_total, "
        "SUM(score = 5) AS promoters, SUM(score <= 2) AS detractors FROM survey_response "
        "GROUP BY agent) s ON s.agent = a.id WHERE c.agent IS NOT NULL OR s.agent IS NOT "
        "NULL ORDER BY response_bp, a.name"
    ),
    alert=("detractors", 0),
)

report(
    "survey_score_by_queue",
    "interactions",
    "Survey score balance by queue of the linked call",
    (
        "SELECT q.name AS queue, COUNT(*) AS responses, SUM(s.score) * 100 / COUNT(*) AS "
        "avg_score_x100, SUM(s.score = 5) AS promoters, SUM(s.score IN (3,4)) AS "
        "mid_scores, SUM(s.score <= 2) AS detractors, (SUM(s.score = 5) - SUM(s.score "
        "<= 2)) * 10000 / COUNT(*) AS net_bp, SUM(s.status = 'received') AS unreviewed, "
        "SUM(s.status = 'reviewed') AS reviewed, SUM(s.status = 'actioned') AS actioned "
        "FROM survey_response s JOIN call c ON c.id = s.call JOIN queue q ON q.id = "
        "c.queue GROUP BY q.name ORDER BY net_bp, q.name"
    ),
    alert=("unreviewed", 0),
)

report(
    "survey_comment_coverage_by_score",
    "interactions",
    "Survey comment coverage by score",
    (
        "SELECT score, COUNT(*) AS responses, SUM(comment IS NOT NULL AND comment != '') "
        "AS with_comment, SUM(comment IS NOT NULL AND comment != '') * 10000 / COUNT(*) "
        "AS comment_bp, SUM(status = 'received') AS unreviewed, SUM(status = 'reviewed') "
        "AS reviewed, SUM(status = 'actioned') AS actioned, SUM(score <= 2 AND status = "
        "'received') AS unreviewed_low FROM survey_response GROUP BY score ORDER BY score "
        "DESC"
    ),
    alert=("unreviewed_low", 0),
)
