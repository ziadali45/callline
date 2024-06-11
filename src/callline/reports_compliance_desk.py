"""Compliance-desk reports: ageing, windows, coverage, and uphold rates.

Ages are whole days from ``unixepoch`` differences divided by 86400 and
ratios are integer basis points (multiplication before division), so
every figure is exact. ``:as_of`` is always supplied by the caller.
Decided complaints are the upheld/rejected ones; closed complaints are
counted apart because their outcome is no longer visible in status.
"""

from callline.reports_engine import report

report(
    "finding_ageing_bands",
    "compliance",
    "Open audit findings by age band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-14', -100000, 14), ('15-30', 15, 30), "
        "('31-90', 31, 90), ('91+', 91, 100000)) "
        "SELECT b.band AS band, COUNT(f.id) AS findings, "
        "SUM(CASE WHEN f.severity IN ('high','critical') THEN 1 ELSE 0 END) "
        "AS high_or_critical, "
        "SUM(CASE WHEN f.due_on < :as_of THEN 1 ELSE 0 END) AS overdue, "
        "COUNT(f.id) * 10000 / MAX((SELECT COUNT(*) FROM audit_finding "
        "WHERE status IN ('open','in_progress')), 1) AS share_bp "
        "FROM bands b LEFT JOIN audit_finding f ON f.status IN ('open','in_progress') "
        "AND (unixepoch(:as_of) - unixepoch(f.found_on)) / 86400 BETWEEN b.lo AND b.hi "
        "GROUP BY b.band, b.lo ORDER BY b.lo"
    ),
    alert=("overdue", 0),
)

report(
    "overdue_data_requests_by_kind",
    "compliance",
    "Open and overdue data requests by kind",
    (
        "SELECT kind, COUNT(*) AS open_requests, "
        "SUM(CASE WHEN due_on < :as_of THEN 1 ELSE 0 END) AS overdue, "
        "SUM(CASE WHEN due_on >= :as_of "
        "AND (unixepoch(due_on) - unixepoch(:as_of)) / 86400 <= 7 THEN 1 ELSE 0 END) "
        "AS due_within_7, "
        "COALESCE(MAX(CASE WHEN due_on < :as_of "
        "THEN (unixepoch(:as_of) - unixepoch(due_on)) / 86400 END), 0) "
        "AS oldest_overdue_days, "
        "SUM((unixepoch(:as_of) - unixepoch(received_on)) / 86400) * 10 / COUNT(*) "
        "AS avg_age_days_x10, "
        "SUM(CASE WHEN due_on < :as_of THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS overdue_bp "
        "FROM data_request WHERE status IN ('received','in_progress') GROUP BY kind "
        "ORDER BY overdue_bp DESC, kind"
    ),
    alert=("overdue", 0),
)

report(
    "breach_notification_window_risk",
    "compliance",
    "Unnotified breaches against the 72-hour notification window",
    (
        "SELECT code, title, severity, status, records_affected, "
        "(unixepoch(:as_of) - unixepoch(discovered_at)) / 3600 AS hours_since_discovery, "
        "72 - (unixepoch(:as_of) - unixepoch(discovered_at)) / 3600 AS hours_to_72h, "
        "CASE WHEN (unixepoch(:as_of) - unixepoch(discovered_at)) / 3600 > 72 "
        "THEN 'past_72h' WHEN (unixepoch(:as_of) - unixepoch(discovered_at)) / 3600 > 48 "
        "THEN '48_to_72h' ELSE 'within_48h' END AS window_state "
        "FROM breach_incident WHERE status IN ('reported','contained') AND notified = 0 "
        "ORDER BY hours_since_discovery DESC, code"
    ),
    alert=("hours_since_discovery", 48),
)

report(
    "consent_coverage_by_channel",
    "compliance",
    "Consent coverage by capture channel",
    (
        "SELECT source AS channel, COUNT(*) AS records, "
        "COUNT(DISTINCT customer_ref) AS customers, "
        "SUM(CASE WHEN status = 'active' AND granted = 1 THEN 1 ELSE 0 END) "
        "AS active_granted, "
        "SUM(CASE WHEN status = 'active' AND granted = 0 THEN 1 ELSE 0 END) "
        "AS active_not_granted, "
        "SUM(CASE WHEN status = 'withdrawn' THEN 1 ELSE 0 END) AS withdrawn, "
        "SUM(CASE WHEN status = 'expired' THEN 1 ELSE 0 END) AS expired, "
        "SUM(CASE WHEN status = 'active' AND granted = 1 THEN 1 ELSE 0 END) "
        "* 10000 / COUNT(*) AS coverage_bp "
        "FROM consent_record GROUP BY source ORDER BY coverage_bp, channel"
    ),
    alert=("active_not_granted", 0),
)

report(
    "complaint_uphold_rate_by_category",
    "compliance",
    "Complaint uphold rate by category",
    (
        "SELECT category, COUNT(*) AS complaints, "
        "SUM(status IN ('received','investigating')) AS open_cases, "
        "SUM(status = 'upheld') AS upheld, SUM(status = 'rejected') AS rejected, "
        "SUM(status = 'closed') AS closed, "
        "SUM(status IN ('upheld','rejected')) AS decided, "
        "SUM(status = 'upheld') * 10000 / MAX(SUM(status IN ('upheld','rejected')), 1) "
        "AS uphold_bp, SUM(severity = 'high') AS high_severity "
        "FROM complaint GROUP BY category ORDER BY uphold_bp DESC, category"
    ),
    alert=("uphold_bp", 5000),
)

report(
    "repeat_findings_by_owner",
    "compliance",
    "Repeat audit findings by check owner",
    (
        "SELECT c.owner AS owner, COUNT(DISTINCT c.id) AS checks, COUNT(*) AS findings, "
        "SUM(f.status IN ('open','in_progress')) AS open_findings, "
        "SUM(f.status = 'resolved') AS resolved, "
        "SUM(f.status = 'accepted_risk') AS accepted_risk, "
        "SUM(f.severity = 'critical' AND f.status IN ('open','in_progress')) "
        "AS critical_open, "
        "COALESCE(MAX(CASE WHEN f.status IN ('open','in_progress') "
        "THEN (unixepoch(:as_of) - unixepoch(f.found_on)) / 86400 END), 0) "
        "AS oldest_open_days, "
        "SUM(f.status IN ('open','in_progress')) * 10000 / COUNT(*) AS open_bp "
        "FROM audit_finding f JOIN compliance_check c ON c.id = f.compliance_check "
        "GROUP BY c.owner HAVING COUNT(*) >= 2 ORDER BY critical_open DESC, owner"
    ),
    alert=("critical_open", 0),
)
