"""Scheduling-desk reports: swap fairness and absence patterns.

Ratios are integer basis points (multiplication before division) and
ages are whole days from ``unixepoch`` differences divided by 86400,
so every figure is exact; ``:as_of`` is caller-supplied. A completed
swap is the fairness unit: net covers compare covers completed for
others against requests completed by others.
"""

from callline.reports_engine import report

report(
    "swap_reciprocity_by_agent",
    "scheduling",
    "Swap giving against taking by agent",
    (
        "WITH sides AS (SELECT requester AS agent, COUNT(*) AS requests, SUM(status = "
        "'completed') AS requests_completed, 0 AS covers, 0 AS covers_completed FROM "
        "shift_swap GROUP BY requester UNION ALL SELECT cover, 0, 0, COUNT(*), SUM(status = "
        "'completed') FROM shift_swap GROUP BY cover), totals AS (SELECT agent, SUM(requests) "
        "AS requests, SUM(requests_completed) AS requests_completed, SUM(covers) AS covers, "
        "SUM(covers_completed) AS covers_completed FROM sides GROUP BY agent) SELECT a.name AS "
        "agent, t.requests, t.requests_completed, t.covers, t.covers_completed, "
        "t.covers_completed - t.requests_completed AS net_covers, MIN(t.covers_completed, "
        "t.requests_completed) * 10000 / MAX(MAX(t.covers_completed, t.requests_completed), 1) "
        "AS reciprocity_bp FROM totals t JOIN agent a ON a.id = t.agent ORDER BY net_covers "
        "DESC, agent"
    ),
    alert=("net_covers", 0),
)
report(
    "swap_pair_balance",
    "scheduling",
    "Swap balance between each requester and cover pair",
    (
        "WITH pairs AS (SELECT requester, cover, COUNT(*) AS swaps, SUM(status = 'completed') "
        "AS completed, SUM(status = 'rejected') AS rejected, SUM(status IN "
        "('requested','approved')) AS open_swaps FROM shift_swap GROUP BY requester, cover) "
        "SELECT r.name AS requester, c.name AS cover, p.swaps, p.completed, p.rejected, "
        "p.open_swaps, COALESCE(q.completed, 0) AS reverse_completed, p.completed - "
        "COALESCE(q.completed, 0) AS balance FROM pairs p JOIN agent r ON r.id = p.requester "
        "JOIN agent c ON c.id = p.cover LEFT JOIN pairs q ON q.requester = p.cover AND q.cover "
        "= p.requester ORDER BY balance DESC, requester, cover"
    ),
    alert=("open_swaps", 0),
)
report(
    "open_swap_lead_time_bands",
    "scheduling",
    "Open swaps by days until the shift starts",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('past', -100000, -1), ('0-1', 0, 1), ('2-7', 2, "
        "7), ('8+', 8, 100000)), open_swaps AS (SELECT w.id, w.requester, w.cover, s.queue, "
        "s.starts_at FROM shift_swap w JOIN shift s ON s.id = w.shift WHERE w.status IN "
        "('requested','approved')) SELECT b.band AS band, COUNT(x.id) AS open_swaps, "
        "COUNT(DISTINCT x.requester) AS requesters, COUNT(DISTINCT x.cover) AS covers, "
        "COUNT(DISTINCT x.queue) AS queues, COUNT(x.id) * 10000 / MAX((SELECT COUNT(*) FROM "
        "open_swaps), 1) AS share_bp, CASE WHEN b.band = 'past' THEN COUNT(x.id) ELSE 0 END AS "
        "past_due FROM bands b LEFT JOIN open_swaps x ON (unixepoch(date(x.starts_at)) - "
        "unixepoch(:as_of)) / 86400 BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("past_due", 0),
)
report(
    "swap_outcome_rate_by_queue",
    "scheduling",
    "Swap completion and open load by the queue of the swapped shift",
    (
        "SELECT q.name AS queue, COUNT(*) AS swaps, SUM(w.status = 'completed') AS completed, "
        "SUM(w.status IN ('requested','approved')) AS open_swaps, SUM(w.status = 'completed') "
        "* 10000 / COUNT(*) AS completion_bp FROM shift_swap w JOIN shift s ON s.id = w.shift "
        "JOIN queue q ON q.id = s.queue GROUP BY q.id, q.name ORDER BY completion_bp, queue"
    ),
    alert=("open_swaps", 2),
)
