"""Scheduling-desk load reports: leave liability, overtime, holidays.

Liability is the approved leave still to run at ``:as_of``: the whole
request when it starts later, otherwise the remaining span capped at
the requested days. Ratios are integer basis points and holiday
minutes come from ``unixepoch`` differences, so figures stay exact.
"""

from callline.reports_engine import report

report(
    "leave_liability_by_kind",
    "scheduling",
    "Approved leave still to run by kind",
    (
        "WITH per_kind AS (SELECT kind, SUM(status IN ('approved','taken') AND ends_on >= "
        ":as_of) AS requests, COUNT(DISTINCT CASE WHEN status IN ('approved','taken') AND "
        "ends_on >= :as_of THEN agent END) AS agents, SUM(CASE WHEN status IN "
        "('approved','taken') AND ends_on >= :as_of THEN days ELSE 0 END) AS days_total, "
        "SUM(CASE WHEN status IN ('approved','taken') AND ends_on >= :as_of THEN MIN(days, "
        "(unixepoch(ends_on) - unixepoch(MAX(starts_on, :as_of))) / 86400 + 1) ELSE 0 END) AS "
        "liability_days, SUM(status = 'requested') AS pending_requests, SUM(CASE WHEN status "
        "= 'requested' THEN days ELSE 0 END) AS pending_days FROM leave_request GROUP BY kind) "
        "SELECT kind, requests, agents, days_total, liability_days, pending_requests, "
        "pending_days, liability_days * 10000 / MAX(days_total, 1) AS liability_bp FROM "
        "per_kind ORDER BY liability_days DESC, kind"
    ),
    alert=("liability_days", 10),
)
report(
    "leave_liability_by_agent",
    "scheduling",
    "Approved leave still to run by agent",
    (
        "SELECT a.name AS agent, SUM(l.status IN ('approved','taken') AND l.ends_on >= :as_of) "
        "AS requests, COUNT(DISTINCT CASE WHEN l.status IN ('approved','taken') AND l.ends_on "
        ">= :as_of THEN l.kind END) AS kinds, SUM(CASE WHEN l.status IN ('approved','taken') "
        "AND l.ends_on >= :as_of THEN l.days ELSE 0 END) AS days_total, SUM(CASE WHEN l.status "
        "IN ('approved','taken') AND l.ends_on >= :as_of THEN MIN(l.days, (unixepoch(l.ends_on) "
        "- unixepoch(MAX(l.starts_on, :as_of))) / 86400 + 1) ELSE 0 END) AS liability_days, "
        "MIN(CASE WHEN l.status IN ('approved','taken') AND l.ends_on >= :as_of THEN "
        "l.starts_on END) AS next_start, SUM(l.status = 'requested') AS pending_requests, "
        "SUM(CASE WHEN l.status = 'requested' THEN l.days ELSE 0 END) AS pending_days FROM "
        "leave_request l JOIN agent a ON a.id = l.agent GROUP BY a.id, a.name ORDER BY "
        "liability_days DESC, agent"
    ),
    alert=("liability_days", 10),
)
report(
    "leave_start_lead_bands",
    "scheduling",
    "Open leave by days until it starts",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('past', -100000, -1), ('0-7', 0, 7), ('8-30', 8, "
        "30), ('31+', 31, 100000)) SELECT b.band AS band, COUNT(l.id) AS requests, "
        "COALESCE(SUM(l.days), 0) AS days, COUNT(DISTINCT l.agent) AS agents, "
        "COALESCE(SUM(l.status = 'approved'), 0) AS approved, COALESCE(SUM(l.status = "
        "'requested'), 0) AS pending, COUNT(l.id) * 10000 / MAX((SELECT COUNT(*) FROM "
        "leave_request WHERE status IN ('requested','approved')), 1) AS share_bp FROM bands b "
        "LEFT JOIN leave_request l ON l.status IN ('requested','approved') AND "
        "(unixepoch(l.starts_on) - unixepoch(:as_of)) / 86400 BETWEEN b.lo AND b.hi GROUP BY "
        "b.band, b.lo ORDER BY b.lo"
    ),
    alert=("pending", 0),
)
