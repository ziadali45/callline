"""workforce dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "forecast_parent_context_audit",
    "workforce",
    "forecast records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM forecast),1) AS share_bp, "
        "COALESCE(SUM(t.expected_contacts),0) AS total_expected_contacts, "
        "COALESCE(MAX(t.expected_contacts),0) AS max_expected_contacts, "
        "COALESCE(SUM(t.expected_aht_seconds),0) AS total_expected_aht_seconds, "
        "COALESCE(MAX(t.expected_aht_seconds),0) AS max_expected_aht_seconds FROM forecast t "
        "LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status ORDER BY "
        "records DESC, p.code, t.status "
    ),
)

report(
    "staffing_plan_parent_context_audit",
    "workforce",
    "staffing plan records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM staffing_plan),1) AS share_bp, "
        "COALESCE(SUM(t.required_agents),0) AS total_required_agents, "
        "COALESCE(MAX(t.required_agents),0) AS max_required_agents, "
        "COALESCE(SUM(t.planned_agents),0) AS total_planned_agents, "
        "COALESCE(MAX(t.planned_agents),0) AS max_planned_agents FROM staffing_plan t LEFT JOIN "
        "queue p ON p.id = t.queue GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)

report(
    "adherence_event_parent_context_audit",
    "workforce",
    "adherence event records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM adherence_event),1) AS share_bp, "
        "COALESCE(SUM(t.minutes),0) AS total_minutes, COALESCE(MAX(t.minutes),0) AS max_minutes "
        "FROM adherence_event t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "aux_code_dependents_audit",
    "workforce",
    "aux code dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM break_entry "
        "WHERE aux_code = t.id) AS break_entry_records, (SELECT COUNT(*) FROM break_entry WHERE "
        "aux_code = t.id AND status NOT IN ('flagged')) AS break_entry_open, (SELECT "
        "COALESCE(SUM(minutes),0) FROM break_entry WHERE aux_code = t.id) AS "
        "break_entry_minutes_total FROM aux_code t GROUP BY t.status ORDER BY t.status "
    ),
)

report(
    "break_entry_parent_context_audit",
    "workforce",
    "break entry records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM break_entry),1) AS share_bp, "
        "COALESCE(SUM(t.minutes),0) AS total_minutes, COALESCE(MAX(t.minutes),0) AS max_minutes "
        "FROM break_entry t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "service_snapshot_parent_context_audit",
    "workforce",
    "service snapshot records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM service_snapshot),1) AS "
        "share_bp, COALESCE(SUM(t.offered),0) AS total_offered, COALESCE(MAX(t.offered),0) AS "
        "max_offered, COALESCE(SUM(t.answered),0) AS total_answered, "
        "COALESCE(MAX(t.answered),0) AS max_answered FROM service_snapshot t LEFT JOIN queue p "
        "ON p.id = t.queue GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, "
        "t.status "
    ),
)
