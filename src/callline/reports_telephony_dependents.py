"""telephony dependent and parent-context audit reports."""

from callline.reports_engine import report

report(
    "trunk_parent_context_audit",
    "telephony",
    "trunk records in site context",
    (
        "SELECT p.code AS site_code, p.status AS site_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM trunk),1) AS share_bp, "
        "COALESCE(SUM(t.channels),0) AS total_channels, COALESCE(MAX(t.channels),0) AS "
        "max_channels, COALESCE(SUM(t.monthly_cost),0) AS total_monthly_cost, "
        "COALESCE(MAX(t.monthly_cost),0) AS max_monthly_cost FROM trunk t LEFT JOIN site p ON "
        "p.id = t.site GROUP BY p.code, p.status, t.status ORDER BY records DESC, p.code, "
        "t.status "
    ),
)

report(
    "extension_parent_context_audit",
    "telephony",
    "extension records in agent context",
    (
        "SELECT p.code AS agent_code, p.status AS agent_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM extension),1) AS share_bp FROM "
        "extension t LEFT JOIN agent p ON p.id = t.agent GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "ivr_flow_dependents_audit",
    "telephony",
    "ivr flow dependent records by parent status",
    (
        "SELECT t.status AS status, COUNT(*) AS records, (SELECT COUNT(*) FROM ivr_node WHERE "
        "flow = t.id) AS ivr_node_records, (SELECT COUNT(*) FROM ivr_node WHERE flow = t.id AND "
        "status NOT IN ('retired')) AS ivr_node_open FROM ivr_flow t GROUP BY t.status ORDER BY "
        "t.status "
    ),
)

report(
    "ivr_flow_parent_context_audit",
    "telephony",
    "ivr flow records in queue context",
    (
        "SELECT p.code AS queue_code, p.status AS queue_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM ivr_flow),1) AS share_bp, "
        "COALESCE(SUM(t.version),0) AS total_version, COALESCE(MAX(t.version),0) AS max_version "
        "FROM ivr_flow t LEFT JOIN queue p ON p.id = t.queue GROUP BY p.code, p.status, "
        "t.status ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "ivr_node_parent_context_audit",
    "telephony",
    "ivr node records in ivr flow context",
    (
        "SELECT p.code AS flow_code, p.status AS flow_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM ivr_node),1) AS share_bp FROM "
        "ivr_node t LEFT JOIN ivr_flow p ON p.id = t.flow GROUP BY p.code, p.status, t.status "
        "ORDER BY records DESC, p.code, t.status "
    ),
)

report(
    "recording_parent_context_audit",
    "telephony",
    "recording records in call context",
    (
        "SELECT p.code AS call_code, p.status AS call_status, t.status AS status, COUNT(*) AS "
        "records, COUNT(*) * 10000 / MAX((SELECT COUNT(*) FROM recording),1) AS share_bp, "
        "COALESCE(SUM(t.duration_seconds),0) AS total_duration_seconds, "
        "COALESCE(MAX(t.duration_seconds),0) AS max_duration_seconds FROM recording t LEFT JOIN "
        "call p ON p.id = t.call GROUP BY p.code, p.status, t.status ORDER BY records DESC, "
        "p.code, t.status "
    ),
)
