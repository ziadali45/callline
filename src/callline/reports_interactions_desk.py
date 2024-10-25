"""Interactions-desk reports: channel mix, handle time, callback promises.

Ratios are integer basis points (multiplication before division) and
averages are scaled by 100, so every figure is exact; ages use
``unixepoch`` differences against the bound ``:as_of``, never the wall
clock. Handle time is talk plus wrapup on completed calls. A callback
promise counts as kept only once completed; failed and overdue-open
promises count against it, cancelled ones do not.
"""

from callline.reports_engine import report

report(
    "channel_mix_by_queue",
    "interactions",
    "Digital channel mix within each queue",
    (
        "SELECT q.name AS queue, i.channel, COUNT(*) AS interactions, COUNT(*) * 10000 / "
        "SUM(COUNT(*)) OVER (PARTITION BY q.name) AS share_bp, SUM(i.resolved) AS "
        "resolved_flag, SUM(i.status IN ('open','pending')) AS still_open, "
        "SUM(i.first_response_seconds IS NULL) AS unanswered, COALESCE(SUM(i."
        "first_response_seconds), 0) * 100 / MAX(SUM(i.first_response_seconds IS NOT "
        "NULL), 1) AS avg_first_response_x100 FROM interaction i JOIN queue q ON q.id = "
        "i.queue GROUP BY q.name, i.channel ORDER BY q.name, share_bp DESC, i.channel"
    ),
    alert=("unanswered", 0),
)

report(
    "channel_mix_overall",
    "interactions",
    "Digital channel mix across all queues",
    (
        "SELECT channel, COUNT(*) AS interactions, COUNT(*) * 10000 / (SELECT COUNT(*) "
        "FROM interaction) AS share_bp, COUNT(DISTINCT customer_ref) AS customers, "
        "SUM(resolved) AS resolved_flag, SUM(status IN ('resolved','closed')) AS "
        "finished, SUM(status IN ('open','pending')) AS still_open, SUM(status IN "
        "('resolved','closed')) * 10000 / COUNT(*) AS finished_bp, SUM(first_response_"
        "seconds IS NULL) AS unanswered, COALESCE(SUM(first_response_seconds), 0) * 100 "
        "/ MAX(SUM(first_response_seconds IS NOT NULL), 1) AS avg_first_response_x100 "
        "FROM interaction GROUP BY channel ORDER BY share_bp DESC, channel"
    ),
    alert=("unanswered", 0),
)

report(
    "voice_vs_digital_mix_by_queue",
    "interactions",
    "Voice calls against digital interactions by queue",
    (
        "SELECT q.name AS queue, COALESCE(c.voice_calls, 0) AS voice_calls, "
        "COALESCE(i.digital, 0) AS digital, COALESCE(c.voice_calls, 0) + COALESCE(i."
        "digital, 0) AS total_contacts, COALESCE(c.voice_calls, 0) * 10000 / MAX(COALESCE"
        "(c.voice_calls, 0) + COALESCE(i.digital, 0), 1) AS voice_bp, COALESCE(i.digital, "
        "0) * 10000 / MAX(COALESCE(c.voice_calls, 0) + COALESCE(i.digital, 0), 1) AS "
        "digital_bp, COALESCE(c.abandoned, 0) AS abandoned, COALESCE(c.abandoned, 0) * "
        "10000 / MAX(c.voice_calls, 1) AS abandon_bp FROM queue q LEFT JOIN (SELECT "
        "queue, COUNT(*) AS voice_calls, SUM(status = 'abandoned') AS abandoned FROM call "
        "GROUP BY queue) c ON c.queue = q.id LEFT JOIN (SELECT queue, COUNT(*) AS digital "
        "FROM interaction GROUP BY queue) i ON i.queue = q.id WHERE c.queue IS NOT NULL "
        "OR i.queue IS NOT NULL ORDER BY total_contacts DESC, q.name"
    ),
    alert=("abandon_bp", 1000),
)

report(
    "handle_time_bands",
    "interactions",
    "Completed calls by handle-time band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-119', 0, 119), ('120-299', 120, 299), "
        "('300-599', 300, 599), ('600-1199', 600, 1199), ('1200+', 1200, 100000000)) "
        "SELECT b.band AS band, COUNT(c.id) AS calls, COUNT(c.id) * 10000 / MAX((SELECT "
        "COUNT(*) FROM call WHERE status = 'completed'), 1) AS share_bp, COALESCE(SUM(c."
        "talk_seconds), 0) AS talk_seconds, COALESCE(SUM(c.wrapup_seconds), 0) AS "
        "wrapup_seconds, COALESCE(SUM(c.talk_seconds + c.wrapup_seconds), 0) * 100 / "
        "MAX(COUNT(c.id), 1) AS avg_handle_x100 FROM bands b LEFT JOIN call c ON c.status "
        "= 'completed' AND c.talk_seconds + c.wrapup_seconds BETWEEN b.lo AND b.hi GROUP "
        "BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("calls", 1000000),
)

report(
    "handle_time_distribution_by_queue",
    "interactions",
    "Handle-time spread of completed calls by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS calls, MIN(c.talk_seconds + c.wrapup_"
        "seconds) AS min_handle, MAX(c.talk_seconds + c.wrapup_seconds) AS max_handle, "
        "SUM(c.talk_seconds + c.wrapup_seconds) * 100 / COUNT(*) AS avg_handle_x100, "
        "SUM(c.talk_seconds + c.wrapup_seconds <= 120) AS short_calls, SUM(c.talk_seconds "
        "+ c.wrapup_seconds >= 600) AS long_calls, SUM(c.talk_seconds + c.wrapup_seconds "
        ">= 600) * 10000 / COUNT(*) AS long_bp, SUM(c.talk_seconds) AS talk_seconds, "
        "SUM(c.wrapup_seconds) AS wrapup_seconds, SUM(c.wrapup_seconds) * 10000 / SUM(c."
        "talk_seconds + c.wrapup_seconds) AS wrapup_share_bp FROM call c JOIN queue q ON "
        "q.id = c.queue WHERE c.status = 'completed' GROUP BY q.name ORDER BY long_bp "
        "DESC, q.name"
    ),
    alert=("long_bp", 2500),
)

report(
    "handle_time_by_agent_spread",
    "interactions",
    "Handle-time spread of completed calls by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS calls, MIN(c.talk_seconds + c.wrapup_"
        "seconds) AS min_handle, MAX(c.talk_seconds + c.wrapup_seconds) AS max_handle, "
        "MAX(c.talk_seconds + c.wrapup_seconds) - MIN(c.talk_seconds + c.wrapup_seconds) "
        "AS spread_seconds, SUM(c.talk_seconds + c.wrapup_seconds) * 100 / COUNT(*) AS "
        "avg_handle_x100, SUM(c.talk_seconds + c.wrapup_seconds >= 600) AS long_calls, "
        "SUM(c.talk_seconds + c.wrapup_seconds >= 600) * 10000 / COUNT(*) AS long_bp, "
        "SUM(c.wrapup_seconds) * 10000 / SUM(c.talk_seconds + c.wrapup_seconds) AS "
        "wrapup_share_bp FROM call c JOIN agent a ON a.id = c.agent WHERE c.status = "
        "'completed' GROUP BY a.name ORDER BY spread_seconds DESC, a.name"
    ),
    alert=("long_bp", 2500),
)
