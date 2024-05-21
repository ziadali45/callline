"""Report declarations: service desk depth over tickets and contacts.

Second-order (continued) views the base interaction reports do not give: ageing
bands, breach risk, escalation density, callback debt, survey balance,
and first-response spread. Ratios are integer basis points computed by
cross-multiplication (``part * 10000 / whole``) so figures stay exact;
times arrive as the bound ``:as_of`` parameter, never the wall clock.
"""

from callline.reports_engine import report

report(
    "callback_backlog_age",
    "interactions",
    "Callback backlog by age band and queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS pending, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(c.due_at) >= 86400 THEN 1 ELSE 0 END) "
        "AS overdue_over_1d, "
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(c.due_at) BETWEEN 1 AND 86399 "
        "THEN 1 ELSE 0 END) AS overdue_under_1d, "
        "SUM(CASE WHEN unixepoch(c.due_at) - "
        "unixepoch(:as_of) BETWEEN 0 AND 86399 "
        "THEN 1 ELSE 0 END) AS due_within_1d, "
        "SUM(CASE WHEN unixepoch(c.due_at) - "
        "unixepoch(:as_of) >= 86400 THEN 1 ELSE 0 END) "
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
        "SUM(CASE WHEN unixepoch(:as_of) - "
        "unixepoch(s.received_at) >= 604800 THEN 1 ELSE 0 END) "
        "AS stale_over_7d, "
        "MAX((unixepoch(:as_of) - "
        "unixepoch(s.received_at)) / 3600) AS oldest_age_hours "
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
