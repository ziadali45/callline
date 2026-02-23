"""Telephony review reports: trunk headroom, IVR shape, retention.

Headroom subtracts assigned extensions from declared channels per
site; retention horizons compare retention dates with the as-of date.
"""

from callline.reports_engine import report

report(
    "trunk_headroom_review",
    "telephony",
    "Trunk channel headroom per site",
    (
        "SELECT s.code AS site, COUNT(DISTINCT t.id) AS trunks, COALESCE(SUM(CASE "
        "WHEN t.status = 'active' THEN t.channels ELSE 0 END), 0) AS active_channels, "
        "COALESCE(SUM(CASE WHEN t.status = 'active' THEN t.monthly_cost ELSE 0 END), "
        "0) AS monthly_cost, (SELECT COUNT(*) FROM extension e WHERE e.site = s.id "
        "AND e.status = 'assigned') AS assigned_extensions, COALESCE(SUM(CASE WHEN "
        "t.status = 'active' THEN t.channels ELSE 0 END), 0) - (SELECT COUNT(*) FROM "
        "extension e WHERE e.site = s.id AND e.status = 'assigned') AS headroom FROM "
        "site s LEFT JOIN trunk t ON t.site = s.id GROUP BY s.id ORDER BY s.code"
    ),
)

report(
    "extension_assignment_review",
    "telephony",
    "Extension assignment by status",
    (
        "SELECT status, COUNT(*) AS extensions, SUM(agent IS NOT NULL) AS with_agent, "
        "SUM(queue IS NOT NULL) AS with_queue, SUM(site IS NOT NULL) AS with_site, "
        "COUNT(DISTINCT site) AS sites FROM extension GROUP BY status ORDER BY status"
    ),
)

report(
    "ivr_flow_shape_review",
    "telephony",
    "IVR flow node shape",
    (
        "SELECT f.code AS flow, f.name AS name, f.status AS status, f.version AS "
        "version, (SELECT COUNT(*) FROM ivr_node n WHERE n.flow = f.id) AS nodes, "
        "(SELECT COUNT(*) FROM ivr_node n WHERE n.flow = f.id AND n.status = "
        "'active') AS active_nodes, (SELECT COUNT(DISTINCT n.kind) FROM ivr_node n "
        "WHERE n.flow = f.id) AS kinds, (SELECT COUNT(*) FROM ivr_node n WHERE n.flow "
        "= f.id AND n.kind = 'transfer') AS transfers FROM ivr_flow f ORDER BY f.code"
    ),
)

report(
    "ivr_node_kind_review",
    "telephony",
    "IVR nodes by kind",
    (
        "SELECT kind, COUNT(*) AS nodes, SUM(status = 'active') AS active_nodes, "
        "COUNT(DISTINCT flow) AS flows, COUNT(DISTINCT digit) AS digits FROM ivr_node "
        "GROUP BY kind ORDER BY kind"
    ),
)

report(
    "recording_retention_review",
    "telephony",
    "Recording retention horizon",
    (
        "SELECT CASE WHEN retention_until < :as_of THEN 'past_retention' WHEN "
        "retention_until <= date(:as_of, '+30 days') THEN 'within_30d' WHEN "
        "retention_until <= date(:as_of, '+365 days') THEN 'within_year' ELSE 'later' "
        "END AS horizon, COUNT(*) AS recordings, SUM(duration_seconds) AS "
        "duration_seconds, SUM(consent) AS with_consent, SUM(status = 'legal_hold') "
        "AS legal_holds, MIN(retention_until) AS earliest_retention FROM recording "
        "WHERE status <> 'deleted' GROUP BY horizon ORDER BY earliest_retention"
    ),
)

report(
    "recording_consent_review",
    "telephony",
    "Recording consent by status",
    (
        "SELECT status, COUNT(*) AS recordings, SUM(consent) AS with_consent, "
        "SUM(duration_seconds) AS duration_seconds, SUM(duration_seconds) / COUNT(*) "
        "AS avg_duration_seconds FROM recording GROUP BY status ORDER BY status"
    ),
)

report(
    "retention_policy_review",
    "telephony",
    "Retention policies by category",
    (
        "SELECT category, COUNT(*) AS policies, SUM(status = 'active') AS "
        "active_policies, MIN(retain_days) AS shortest_days, MAX(retain_days) AS "
        "longest_days FROM retention_policy GROUP BY category ORDER BY category"
    ),
)

report(
    "trunk_provider_review",
    "telephony",
    "Trunk cost and channels by provider",
    (
        "SELECT provider, COUNT(*) AS trunks, SUM(status = 'active') AS "
        "active_trunks, SUM(channels) AS channels, SUM(monthly_cost) AS monthly_cost, "
        "SUM(monthly_cost) / MAX(SUM(channels), 1) AS cost_per_channel FROM trunk "
        "GROUP BY provider ORDER BY provider"
    ),
)
