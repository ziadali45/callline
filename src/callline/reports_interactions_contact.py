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

report(
    "escalation_reasons",
    "interactions",
    "Escalations by stated reason",
    (
        "SELECT reason, COUNT(*) AS escalations, COUNT(*) * 10000 / (SELECT COUNT(*) "
        "FROM escalation) AS share_bp, SUM(status = 'raised') AS raised, SUM(status = "
        "'acknowledged') AS acknowledged, SUM(status != 'resolved') AS still_open, "
        "SUM(status = 'resolved') AS resolved, SUM(level = 3) AS level_3, SUM(level = 3 "
        "AND status != 'resolved') AS level_3_open, SUM(level) * 100 / COUNT(*) AS "
        "avg_level_x100, COALESCE(MAX(CASE WHEN status != 'resolved' THEN (unixepoch("
        ":as_of) - unixepoch(raised_at)) / 3600 END), 0) AS oldest_open_hours FROM "
        "escalation GROUP BY reason ORDER BY level_3_open DESC, escalations DESC, reason"
    ),
    alert=("level_3_open", 0),
)

report(
    "escalation_reason_by_level",
    "interactions",
    "Escalation reasons split by level",
    (
        "SELECT reason, level, COUNT(*) AS escalations, COUNT(*) * 10000 / SUM(COUNT(*)) "
        "OVER (PARTITION BY reason) AS share_within_reason_bp, SUM(status != 'resolved') "
        "AS still_open, SUM(status = 'resolved') AS resolved, SUM(status = 'resolved') "
        "* 10000 / COUNT(*) AS resolved_bp, COUNT(DISTINCT ticket) AS tickets FROM "
        "escalation GROUP BY reason, level ORDER BY reason, level"
    ),
    alert=("still_open", 1),
)

report(
    "escalation_repeat_tickets",
    "interactions",
    "Tickets escalated more than once",
    (
        "SELECT t.code AS ticket, q.name AS queue, t.priority, t.status, COUNT(*) AS "
        "escalations, MAX(e.level) AS max_level, SUM(e.status != 'resolved') AS "
        "open_escalations, COUNT(DISTINCT e.reason) AS distinct_reasons, MIN(e.raised_at) "
        "AS first_raised_at, MAX(e.raised_at) AS last_raised_at, COALESCE(MAX(CASE WHEN "
        "e.status != 'resolved' THEN (unixepoch(:as_of) - unixepoch(e.raised_at)) / 3600 "
        "END), 0) AS oldest_open_hours FROM escalation e JOIN ticket t ON t.id = e.ticket "
        "JOIN queue q ON q.id = t.queue GROUP BY t.id, t.code, q.name, t.priority, "
        "t.status HAVING COUNT(*) >= 2 ORDER BY open_escalations DESC, escalations DESC, "
        "t.code"
    ),
    alert=("open_escalations", 1),
)

report(
    "interaction_backlog_by_channel",
    "interactions",
    "Open digital backlog age by channel",
    (
        "SELECT channel, COUNT(*) AS backlog, SUM(status = 'open') AS untouched, "
        "SUM(status = 'pending') AS pending, SUM(first_response_seconds IS NULL) AS "
        "unanswered, SUM((unixepoch(:as_of) - unixepoch(started_at)) / 3600 >= 24) AS "
        "stale_24h, MAX((unixepoch(:as_of) - unixepoch(started_at)) / 3600) AS "
        "oldest_age_hours, SUM((unixepoch(:as_of) - unixepoch(started_at)) / 3600) * 10 "
        "/ COUNT(*) AS avg_age_hours_x10, SUM(resolved) AS resolved_flag_open FROM "
        "interaction WHERE status IN ('open','pending') GROUP BY channel ORDER BY "
        "stale_24h DESC, oldest_age_hours DESC, channel"
    ),
    alert=("stale_24h", 0),
)
