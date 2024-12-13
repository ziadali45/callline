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

report(
    "swap_cover_concentration",
    "scheduling",
    "Share of completed swap covers held by each agent",
    (
        "SELECT a.name AS cover, COUNT(*) AS covers, SUM(w.status = 'completed') AS completed, "
        "SUM(w.status IN ('requested','approved')) AS open_covers, COUNT(DISTINCT w.requester) "
        "AS requesters, COUNT(DISTINCT s.queue) AS queues, SUM(w.status = 'completed') * 10000 "
        "/ MAX((SELECT COUNT(*) FROM shift_swap WHERE status = 'completed'), 1) AS share_bp "
        "FROM shift_swap w JOIN agent a ON a.id = w.cover JOIN shift s ON s.id = w.shift GROUP "
        "BY a.id, a.name ORDER BY share_bp DESC, completed DESC, cover"
    ),
    alert=("share_bp", 4000),
)

report(
    "absence_repeat_spells_by_agent",
    "scheduling",
    "Absence spells, kinds, and density by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS absences, COUNT(DISTINCT b.kind) AS kinds, "
        "SUM(b.kind = 'sick') AS sick, SUM(b.kind = 'unauthorised') AS unauthorised, "
        "MIN(b.absence_date) AS first_date, MAX(b.absence_date) AS last_date, "
        "(unixepoch(MAX(b.absence_date)) - unixepoch(MIN(b.absence_date))) / 86400 AS "
        "span_days, COUNT(*) * 10000 / ((unixepoch(MAX(b.absence_date)) - "
        "unixepoch(MIN(b.absence_date))) / 86400 + 1) AS density_bp, SUM(b.status = 'reported') "
        "AS still_reported FROM absence b JOIN agent a ON a.id = b.agent GROUP BY a.id, a.name "
        "ORDER BY absences DESC, agent"
    ),
    alert=("absences", 2),
)

report(
    "absence_kind_mix_by_month",
    "scheduling",
    "Absence kind mix by month",
    (
        "SELECT substr(absence_date, 1, 7) AS month, COUNT(*) AS absences, COUNT(DISTINCT "
        "agent) AS agents, SUM(kind = 'sick') AS sick, SUM(kind = 'unauthorised') AS "
        "unauthorised, SUM(kind = 'emergency') AS emergency, SUM(kind = 'other') AS other, "
        "SUM(kind = 'unauthorised') * 10000 / COUNT(*) AS unauthorised_bp FROM absence GROUP "
        "BY month ORDER BY month"
    ),
    alert=("unauthorised_bp", 2500),
)

report(
    "absence_cluster_by_date",
    "scheduling",
    "Dates with clustered absences",
    (
        "SELECT absence_date, COUNT(*) AS absences, COUNT(DISTINCT agent) AS agents, "
        "COUNT(DISTINCT kind) AS kinds, SUM(kind = 'sick') AS sick, SUM(kind = 'unauthorised') "
        "AS unauthorised, COUNT(*) * 10000 / (SELECT COUNT(*) FROM absence) AS share_bp FROM "
        "absence GROUP BY absence_date HAVING COUNT(*) >= 2 ORDER BY absences DESC, "
        "absence_date"
    ),
    alert=("absences", 2),
)

report(
    "absence_after_leave_by_agent",
    "scheduling",
    "Absences within seven days after approved leave ends",
    (
        "SELECT a.name AS agent, COUNT(DISTINCT b.id) AS absences, COUNT(DISTINCT CASE WHEN "
        "l.id IS NOT NULL THEN b.id END) AS after_leave_7d, COUNT(DISTINCT CASE WHEN l.id IS "
        "NOT NULL THEN b.id END) * 10000 / COUNT(DISTINCT b.id) AS after_bp FROM absence b "
        "JOIN agent a ON a.id = b.agent LEFT JOIN leave_request l ON l.agent = b.agent AND "
        "l.status IN ('approved','taken') AND b.absence_date > l.ends_on AND "
        "unixepoch(b.absence_date) - unixepoch(l.ends_on) <= 7 * 86400 GROUP BY a.id, a.name "
        "ORDER BY after_leave_7d DESC, agent"
    ),
    alert=("after_leave_7d", 1),
)

report(
    "absence_unverified_ageing_bands",
    "scheduling",
    "Unverified absences by age band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-7', -100000, 7), ('8-14', 8, 14), ('15-30', "
        "15, 30), ('31+', 31, 100000)) SELECT b.band AS band, COUNT(x.id) AS reported, "
        "COUNT(DISTINCT x.agent) AS agents, COALESCE(SUM(x.kind = 'unauthorised'), 0) AS "
        "unauthorised, COUNT(x.id) * 10000 / MAX((SELECT COUNT(*) FROM absence WHERE status = "
        "'reported'), 1) AS share_bp, COALESCE(SUM((unixepoch(:as_of) - "
        "unixepoch(x.absence_date)) / 86400 > 7), 0) AS overdue_unverified FROM bands b LEFT "
        "JOIN absence x ON x.status = 'reported' AND (unixepoch(:as_of) - "
        "unixepoch(x.absence_date)) / 86400 BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER "
        "BY b.lo"
    ),
    alert=("overdue_unverified", 0),
)
