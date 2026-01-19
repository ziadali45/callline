"""Telephony second review reports: provider, extension, and IVR views.

Channel cost is integer cents per channel; recording consent counts
separate granted from withheld so compliance gaps stay visible.
"""

from callline.reports_engine import report

report(
    "trunk_provider_cost_review",
    "telephony",
    "Trunk cost by provider",
    (
        "SELECT provider, COUNT(*) AS trunks, SUM(status = 'active') AS active, "
        "SUM(channels) AS channels, SUM(monthly_cost) AS monthly_cost, "
        "SUM(monthly_cost) / MAX(SUM(channels), 1) AS cost_per_channel FROM trunk "
        "GROUP BY provider ORDER BY monthly_cost DESC, provider"
    ),
)

report(
    "extension_site_mix_review",
    "telephony",
    "Extensions by site and status",
    (
        "SELECT s.code AS site, e.status AS status, COUNT(*) AS extensions, "
        "COUNT(DISTINCT e.agent) AS agents, COUNT(DISTINCT e.queue) AS queues FROM "
        "extension e JOIN site s ON s.id = e.site GROUP BY s.id, e.status ORDER BY "
        "s.code, e.status"
    ),
)

report(
    "ivr_flow_node_review",
    "telephony",
    "IVR flows with node counts",
    (
        "SELECT f.code AS flow, f.name AS name, f.status AS status, f.version AS "
        "version, (SELECT COUNT(*) FROM ivr_node n WHERE n.flow = f.id) AS nodes, "
        "(SELECT COUNT(*) FROM ivr_node n WHERE n.flow = f.id AND n.status = "
        "'active') AS active_nodes FROM ivr_flow f ORDER BY f.code"
    ),
)

report(
    "ivr_node_type_mix_review",
    "telephony",
    "IVR nodes by kind",
    (
        "SELECT kind, COUNT(*) AS nodes, SUM(status = 'active') AS active, "
        "COUNT(DISTINCT flow) AS flows FROM ivr_node GROUP BY kind ORDER BY kind"
    ),
)

report(
    "recording_consent_mix_review",
    "telephony",
    "Recordings by consent and status",
    (
        "SELECT consent, status, COUNT(*) AS recordings, SUM(duration_seconds) AS "
        "duration_seconds, MIN(retention_until) AS earliest_retention FROM recording "
        "GROUP BY consent, status ORDER BY consent, status"
    ),
)

report(
    "retention_category_review",
    "telephony",
    "Retention policies by category",
    (
        "SELECT category, COUNT(*) AS policies, SUM(status = 'active') AS active, "
        "MIN(retain_days) AS shortest_days, MAX(retain_days) AS longest_days FROM "
        "retention_policy GROUP BY category ORDER BY category"
    ),
)
