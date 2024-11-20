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
report(
    "overtime_approval_backlog_by_agent",
    "scheduling",
    "Pending overtime approval load by agent",
    (
        "SELECT a.name AS agent, COUNT(*) AS pending_requests, SUM(o.hours) AS pending_hours, "
        "SUM(o.hours * o.rate_multiplier_pct) AS premium_points, MIN(o.work_date) AS "
        "oldest_work_date, SUM(o.work_date < :as_of) AS overdue_pending, "
        "SUM(o.rate_multiplier_pct) / COUNT(*) AS avg_rate_pct FROM overtime_request o JOIN "
        "agent a ON a.id = o.agent WHERE o.status = 'requested' GROUP BY a.id, a.name ORDER BY "
        "pending_hours DESC, agent"
    ),
    alert=("overdue_pending", 0),
)
report(
    "overtime_approval_load_by_month",
    "scheduling",
    "Overtime approval load and outcomes by work month",
    (
        "SELECT substr(work_date, 1, 7) AS month, COUNT(*) AS requests, SUM(status = "
        "'requested') AS pending_requests, SUM(CASE WHEN status = 'requested' THEN hours ELSE "
        "0 END) AS pending_hours, SUM(CASE WHEN status = 'approved' THEN hours ELSE 0 END) AS "
        "approved_hours, SUM(CASE WHEN status = 'worked' THEN hours ELSE 0 END) AS "
        "worked_hours, SUM(CASE WHEN status = 'rejected' THEN hours ELSE 0 END) AS "
        "rejected_hours, SUM(status IN ('approved','worked')) * 10000 / MAX(SUM(status IN "
        "('approved','worked','rejected')), 1) AS approval_bp FROM overtime_request GROUP BY "
        "month ORDER BY month"
    ),
    alert=("pending_hours", 20),
)
report(
    "overtime_rate_band_mix",
    "scheduling",
    "Overtime hours and premium by rate band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0', 0, 0), ('1-25', 1, 25), ('26-50', 26, 50), "
        "('51+', 51, 100000)) SELECT b.band AS band, COUNT(o.id) AS requests, "
        "COALESCE(SUM(o.hours), 0) AS hours, COALESCE(SUM(CASE WHEN o.status IN "
        "('approved','worked') THEN o.hours ELSE 0 END), 0) AS approved_worked_hours, "
        "COALESCE(SUM(CASE WHEN o.status = 'requested' THEN o.hours ELSE 0 END), 0) AS "
        "pending_hours, COALESCE(SUM(o.hours * o.rate_multiplier_pct), 0) AS premium_points, "
        "COALESCE(SUM(o.hours), 0) * 10000 / MAX(COALESCE((SELECT SUM(hours) FROM "
        "overtime_request), 0), 1) AS share_bp FROM bands b LEFT JOIN overtime_request o ON "
        "o.rate_multiplier_pct "
        "BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("pending_hours", 10),
)
