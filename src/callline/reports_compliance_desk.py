"""Compliance-desk reports: ageing, windows, coverage, and uphold rates.

Ages are whole days from ``unixepoch`` differences divided by 86400 and
ratios are integer basis points (multiplication before division), so
every figure is exact; ``:as_of`` is caller-supplied. Decided complaints
are upheld/rejected ones; closed ones are counted apart.
"""

from callline.reports_engine import report

report(
    "finding_ageing_bands",
    "compliance",
    "Open audit findings by age band",
    (
        "WITH bands(band, lo, hi) AS (VALUES ('0-14', -100000, 14), ('15-30', 15, 30), "
        "('31-90', 31, 90), ('91+', 91, 100000)) SELECT b.band AS band, COUNT(f.id) AS "
        "findings, COALESCE(SUM(f.severity IN ('high','critical')), 0) AS "
        "high_or_critical, COALESCE(SUM(f.due_on < :as_of), 0) AS overdue, "
        "COUNT(f.id) * 10000 / MAX((SELECT COUNT(*) FROM audit_finding "
        "WHERE status IN ('open','in_progress')), 1) AS share_bp FROM bands b LEFT JOIN "
        "audit_finding f ON f.status IN ('open','in_progress') AND (unixepoch(:as_of) - "
        "unixepoch(f.found_on)) / 86400 BETWEEN b.lo AND b.hi GROUP BY b.band, b.lo ORDER BY "
        "b.lo"
    ),
    alert=("overdue", 0),
)

report(
    "overdue_data_requests_by_kind",
    "compliance",
    "Open and overdue data requests by kind",
    (
        "SELECT kind, COUNT(*) AS open_requests, SUM(due_on < :as_of) AS overdue, SUM(due_on >= "
        ":as_of AND (unixepoch(due_on) - unixepoch(:as_of)) / 86400 <= 7) AS due_within_7, "
        "COALESCE(MAX(CASE WHEN due_on < :as_of THEN (unixepoch(:as_of) - unixepoch(due_on)) / "
        "86400 END), 0) AS oldest_overdue_days, SUM((unixepoch(:as_of) - "
        "unixepoch(received_on)) / 86400) * 10 / COUNT(*) AS avg_age_days_x10, SUM(due_on < "
        ":as_of) * 10000 / COUNT(*) AS overdue_bp FROM data_request WHERE status IN "
        "('received','in_progress') GROUP BY kind ORDER BY overdue_bp DESC, kind"
    ),
    alert=("overdue", 0),
)

report(
    "breach_notification_window_risk",
    "compliance",
    "Unnotified breaches against the 72-hour window",
    (
        "SELECT code, title, severity, status, records_affected, (unixepoch(:as_of) - "
        "unixepoch(discovered_at)) / 3600 AS hours_since_discovery, 72 - (unixepoch(:as_of) - "
        "unixepoch(discovered_at)) / 3600 AS hours_to_72h, CASE WHEN (unixepoch(:as_of) - "
        "unixepoch(discovered_at)) / 3600 > 72 THEN 'past_72h' WHEN (unixepoch(:as_of) - "
        "unixepoch(discovered_at)) / 3600 > 48 THEN '48_to_72h' ELSE 'within_48h' END AS "
        "window_state FROM breach_incident WHERE status IN ('reported','contained') AND "
        "notified = 0 ORDER BY hours_since_discovery DESC, code"
    ),
    alert=("hours_since_discovery", 48),
)

report(
    "consent_coverage_by_channel",
    "compliance",
    "Consent coverage by capture channel",
    (
        "SELECT source AS channel, COUNT(*) AS records, COUNT(DISTINCT customer_ref) AS "
        "customers, SUM(status = 'active' AND granted = 1) AS active_granted, SUM(status = "
        "'active' AND granted = 0) AS active_not_granted, SUM(status = 'withdrawn') AS "
        "withdrawn, SUM(status = 'expired') AS expired, SUM(status = 'active' AND granted = 1) "
        "* 10000 / COUNT(*) AS coverage_bp FROM consent_record GROUP BY source ORDER BY "
        "coverage_bp, channel"
    ),
    alert=("active_not_granted", 0),
)

report(
    "complaint_uphold_rate_by_category",
    "compliance",
    "Complaint uphold rate by category",
    (
        "SELECT category, COUNT(*) AS complaints, SUM(status IN ('received','investigating')) "
        "AS open_cases, SUM(status = 'upheld') AS upheld, SUM(status = 'rejected') AS rejected, "
        "SUM(status = 'closed') AS closed, SUM(status IN ('upheld','rejected')) AS decided, "
        "SUM(status = 'upheld') * 10000 / MAX(SUM(status IN ('upheld','rejected')), 1) AS "
        "uphold_bp, SUM(severity = 'high') AS high_severity FROM complaint GROUP BY category "
        "ORDER BY uphold_bp DESC, category"
    ),
    alert=("uphold_bp", 5000),
)

report(
    "repeat_findings_by_owner",
    "compliance",
    "Repeat audit findings by check owner",
    (
        "SELECT c.owner AS owner, COUNT(DISTINCT c.id) AS checks, COUNT(*) AS findings, "
        "SUM(f.status IN ('open','in_progress')) AS open_findings, SUM(f.status = 'resolved') "
        "AS resolved, SUM(f.status = 'accepted_risk') AS accepted_risk, SUM(f.severity = "
        "'critical' AND f.status IN ('open','in_progress')) AS critical_open, COALESCE(MAX(CASE "
        "WHEN f.status IN ('open','in_progress') THEN (unixepoch(:as_of) - "
        "unixepoch(f.found_on)) / 86400 END), 0) AS oldest_open_days, SUM(f.status IN "
        "('open','in_progress')) * 10000 / COUNT(*) AS open_bp FROM audit_finding f JOIN "
        "compliance_check c ON c.id = f.compliance_check GROUP BY c.owner HAVING COUNT(*) >= 2 "
        "ORDER BY critical_open DESC, owner"
    ),
    alert=("critical_open", 0),
)

report(
    "check_pass_rate_by_area",
    "compliance",
    "Compliance check pass rate by area",
    (
        "SELECT area, COUNT(*) AS checks, SUM(status = 'passed') AS passed, SUM(status = "
        "'failed') AS failed, SUM(status = 'waived') AS waived, SUM(status IN "
        "('scheduled','in_progress')) AS pending, SUM(status IN ('scheduled','in_progress') AND "
        "due_on < :as_of) AS overdue_pending, SUM(status = 'passed') * 10000 / MAX(SUM(status "
        "IN ('passed','failed')), 1) AS pass_bp FROM compliance_check GROUP BY area ORDER BY "
        "overdue_pending DESC, area"
    ),
    alert=("overdue_pending", 0),
)

report(
    "data_request_turnaround_by_kind",
    "compliance",
    "Data request turnaround by kind",
    (
        "SELECT kind, COUNT(*) AS requests, SUM(status = 'fulfilled') AS fulfilled, SUM(status "
        "= 'rejected') AS rejected, SUM(status IN ('received','in_progress')) AS open_requests, "
        "SUM(status = 'fulfilled') * 10000 / MAX(SUM(status IN ('fulfilled','rejected')), 1) AS "
        "fulfil_bp, SUM((unixepoch(due_on) - unixepoch(received_on)) / 86400) * 10 / COUNT(*) "
        "AS avg_window_days_x10, SUM(status IN ('received','in_progress') AND due_on < :as_of) "
        "AS overdue_open FROM data_request GROUP BY kind ORDER BY fulfil_bp DESC, kind"
    ),
    alert=("overdue_open", 0),
)

report(
    "breach_records_exposure_by_severity",
    "compliance",
    "Breach record exposure by severity",
    (
        "SELECT severity, COUNT(*) AS incidents, SUM(records_affected) AS records_affected, "
        "SUM(notified = 0 AND status != 'closed') AS unnotified_incidents, SUM(CASE WHEN "
        "notified = 0 AND status != 'closed' THEN records_affected ELSE 0 END) AS "
        "unnotified_records, MAX(records_affected) AS largest_incident, SUM(CASE WHEN notified "
        "= 0 AND status != 'closed' THEN records_affected ELSE 0 END) * 10000 / "
        "MAX(SUM(records_affected), 1) AS unnotified_record_bp FROM breach_incident GROUP BY "
        "severity ORDER BY unnotified_records DESC, severity"
    ),
    alert=("unnotified_records", 0),
)

report(
    "consent_withdrawal_by_purpose",
    "compliance",
    "Consent withdrawal rate by purpose",
    (
        "WITH per_purpose AS (SELECT purpose, COUNT(*) AS records, COUNT(DISTINCT customer_ref) "
        "AS customers, SUM(status = 'active' AND granted = 1) AS active_granted, SUM(status = "
        "'withdrawn') AS withdrawn, SUM(status = 'expired') AS expired FROM consent_record "
        "GROUP BY purpose) SELECT purpose, records, customers, active_granted, withdrawn, "
        "expired, withdrawn * 10000 / records AS withdrawal_bp FROM per_purpose ORDER BY "
        "withdrawal_bp DESC, purpose"
    ),
    alert=("withdrawal_bp", 2500),
)

report(
    "complaint_ageing_by_severity",
    "compliance",
    "Open complaint ageing by severity",
    (
        "SELECT severity, COUNT(*) AS open_complaints, SUM(status = 'investigating') AS "
        "investigating, SUM(status = 'received') AS received, MAX((unixepoch(:as_of) - "
        "unixepoch(received_at)) / 86400) AS oldest_open_days, SUM((unixepoch(:as_of) - "
        "unixepoch(received_at)) / 86400) * 10 / COUNT(*) AS avg_open_age_days_x10, "
        "SUM((unixepoch(:as_of) - unixepoch(received_at)) / 86400 > 30) AS stale_over_30, "
        "SUM((unixepoch(:as_of) - unixepoch(received_at)) / 86400 > 30) * 10000 / COUNT(*) AS "
        "stale_bp FROM complaint WHERE status IN ('received','investigating') GROUP BY severity "
        "ORDER BY stale_bp DESC, severity"
    ),
    alert=("stale_over_30", 0),
)

report(
    "complaint_load_by_client",
    "compliance",
    "Complaint load by client",
    (
        "SELECT COALESCE(cl.name, 'unassigned') AS client, COUNT(*) AS complaints, SUM(p.status "
        "IN ('received','investigating')) AS open_cases, SUM(p.status = 'upheld') AS upheld, "
        "SUM(p.status = 'rejected') AS rejected, SUM(p.severity = 'high') AS high_severity, "
        "SUM(p.status = 'upheld') * 10000 / MAX(SUM(p.status IN ('upheld','rejected')), 1) AS "
        "uphold_bp FROM complaint p LEFT JOIN client cl ON cl.id = p.client GROUP BY cl.id, "
        "cl.name ORDER BY open_cases DESC, complaints DESC, client"
    ),
    alert=("open_cases", 1),
)
