"""Report declarations: compliance insight depth.

Second-order views over checks, findings, requests, breaches, consent,
and complaints: owner workload, severity concentration by area, repeat
requesters, discovery timing, consent source mix, and due horizons.
Ratios are integer basis points; time arrives as bound parameters.
"""

from callline.reports_engine import report

report(
    "check_owner_workload",
    "compliance",
    "Open compliance checks and findings by owner",
    (
        "SELECT c.owner AS owner, COUNT(DISTINCT c.id) AS checks, "
        "COUNT(DISTINCT CASE WHEN c.status IN ('scheduled','in_progress') "
        "THEN c.id END) AS open_checks, COUNT(DISTINCT CASE WHEN c.status = 'failed' "
        "THEN c.id END) AS failed_checks, COUNT(f.id) AS findings, "
        "COALESCE(SUM(f.status IN ('open','in_progress')), 0) AS open_findings, "
        "COALESCE(SUM(f.status IN ('open','in_progress') AND f.due_on < :as_of), 0) "
        "AS overdue_findings FROM compliance_check c LEFT JOIN audit_finding f "
        "ON f.compliance_check = c.id GROUP BY c.owner "
        "ORDER BY overdue_findings DESC, open_findings DESC, c.owner"
    ),
    alert=("overdue_findings", 0),
)

report(
    "finding_severity_by_area",
    "compliance",
    "Open finding severity mix by check area",
    (
        "SELECT c.area AS area, COUNT(f.id) AS findings, "
        "SUM(f.status IN ('open','in_progress')) AS open_findings, "
        "SUM(f.status IN ('open','in_progress') AND f.severity = 'critical') AS critical_open, "
        "SUM(f.status IN ('open','in_progress') AND f.severity = 'high') AS high_open, "
        "SUM(f.status = 'resolved') AS resolved, "
        "SUM(f.status = 'accepted_risk') AS accepted_risk, "
        "SUM(f.status IN ('open','in_progress') AND f.severity IN ('high','critical')) "
        "* 10000 / MAX(SUM(f.status IN ('open','in_progress')), 1) AS severe_open_bp "
        "FROM compliance_check c JOIN audit_finding f ON f.compliance_check = c.id "
        "GROUP BY c.area ORDER BY severe_open_bp DESC, c.area"
    ),
    alert=("critical_open", 0),
)

report(
    "repeat_data_requesters",
    "compliance",
    "Data requests per requester with open exposure",
    (
        "SELECT requester_ref, COUNT(*) AS requests, "
        "SUM(status IN ('received','in_progress')) AS open_requests, "
        "SUM(kind = 'erasure') AS erasure_requests, SUM(status = 'fulfilled') AS fulfilled, "
        "SUM(status = 'rejected') AS rejected, MIN(received_on) AS first_received_on, "
        "MAX(due_on) AS latest_due_on FROM data_request GROUP BY requester_ref "
        "HAVING COUNT(*) > 1 ORDER BY open_requests DESC, requests DESC, requester_ref"
    ),
    alert=("open_requests", 1),
)

report(
    "breach_discovery_weekday",
    "compliance",
    "Breach incidents by discovery weekday",
    (
        "SELECT CAST(strftime('%w', discovered_at) AS INTEGER) AS weekday, "
        "COUNT(*) AS incidents, SUM(records_affected) AS records_affected, "
        "SUM(notified = 0 AND status != 'closed') AS unnotified, "
        "MAX(records_affected) AS largest_incident, "
        "SUM(severity IN ('high','critical')) AS severe_incidents "
        "FROM breach_incident GROUP BY weekday ORDER BY weekday"
    ),
    alert=("unnotified", 0),
)

report(
    "consent_source_purpose_mix",
    "compliance",
    "Active consent by source and purpose",
    (
        "SELECT source, purpose, COUNT(*) AS records, SUM(granted) AS granted, "
        "SUM(status = 'active' AND granted = 1) AS active_granted, "
        "SUM(status = 'withdrawn') AS withdrawn, SUM(status = 'expired') AS expired, "
        "SUM(status = 'active' AND granted = 1) * 10000 / COUNT(*) AS active_granted_bp "
        "FROM consent_record GROUP BY source, purpose "
        "ORDER BY active_granted DESC, source, purpose"
    ),
    alert=("withdrawn", 5),
)

report(
    "complaint_client_severity",
    "compliance",
    "Complaint severity and outcome by client",
    (
        "SELECT COALESCE(c.name, 'no-client') AS client, COUNT(*) AS complaints, "
        "SUM(p.severity = 'high') AS high_severity, "
        "SUM(p.status IN ('received','investigating')) AS open_complaints, "
        "SUM(p.status = 'upheld') AS upheld, SUM(p.status = 'rejected') AS rejected, "
        "SUM(p.status = 'closed') AS closed, "
        "SUM(p.status = 'upheld') * 10000 / MAX(SUM(p.status IN ('upheld','rejected')), 1) "
        "AS uphold_bp FROM complaint p LEFT JOIN client c ON c.id = p.client "
        "GROUP BY c.name ORDER BY open_complaints DESC, complaints DESC, client"
    ),
    alert=("high_severity", 2),
)

report(
    "check_evidence_gaps",
    "compliance",
    "Checks without evidence by area and status",
    (
        "SELECT area, status, COUNT(*) AS checks, "
        "SUM(evidence_ref IS NULL OR evidence_ref = '') AS without_evidence, "
        "SUM(evidence_ref IS NOT NULL AND evidence_ref != '') AS with_evidence, "
        "SUM(evidence_ref IS NULL OR evidence_ref = '') * 10000 / COUNT(*) "
        "AS missing_bp, MIN(due_on) AS earliest_due_on FROM compliance_check "
        "GROUP BY area, status ORDER BY missing_bp DESC, area, status"
    ),
    alert=("without_evidence", 0),
)

report(
    "finding_due_horizon",
    "compliance",
    "Open findings by due horizon",
    (
        "SELECT CASE WHEN due_on < :as_of THEN 'overdue' "
        "WHEN due_on <= date(:as_of, '+7 days') THEN 'due_7d' "
        "WHEN due_on <= date(:as_of, '+30 days') THEN 'due_30d' ELSE 'later' END AS horizon, "
        "COUNT(*) AS findings, SUM(severity = 'critical') AS critical, "
        "SUM(severity = 'high') AS high, MIN(due_on) AS earliest_due_on, "
        "COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM audit_finding "
        "WHERE status IN ('open','in_progress')), 1) AS share_bp "
        "FROM audit_finding WHERE status IN ('open','in_progress') "
        "GROUP BY horizon ORDER BY earliest_due_on"
    ),
    alert=("critical", 0),
)
