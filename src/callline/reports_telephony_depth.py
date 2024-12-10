"""Report declarations: telephony depth views.

Second-order telephony views: provider channel load, extension
site mix, IVR version load, node kind mix, recording consent load,
retention category load, queue telephony depth, and site trunk
depth. Money is integer cents.
"""

from callline.reports_engine import report

report(
    "trunk_provider_load",
    "telephony",
    "Trunks by provider",
    (
        "SELECT provider, COUNT(*) AS trunks, SUM(channels) AS channels, "
        "SUM(monthly_cost) AS monthly_cost_cents, SUM(status = 'active') AS active, "
        "SUM(monthly_cost) * 100 / MAX(SUM(channels), 1) AS cost_per_channel_x100 "
        "FROM trunk GROUP BY provider ORDER BY provider"
    ),
)
report(
    "extension_site_mix",
    "telephony",
    "Extensions by site",
    (
        "SELECT COALESCE(s.name, 'unassigned') AS site, COUNT(*) AS extensions, "
        "SUM(e.status = 'assigned') AS assigned, SUM(e.status = 'available') AS available, "
        "SUM(e.status = 'disabled') AS disabled FROM extension e "
        "LEFT JOIN site s ON s.id = e.site GROUP BY site ORDER BY site"
    ),
    alert=("disabled", 2),
)
report(
    "ivr_version_load",
    "telephony",
    "IVR flows by version",
    (
        "SELECT version, COUNT(*) AS flows, SUM(status = 'live') AS live, "
        "SUM(status = 'testing') AS testing, COUNT(DISTINCT queue) AS queues "
        "FROM ivr_flow GROUP BY version ORDER BY version"
    ),
)
report(
    "ivr_node_kind_mix",
    "telephony",
    "IVR nodes by kind",
    (
        "SELECT kind, COUNT(*) AS nodes, SUM(status = 'active') AS active, "
        "COUNT(DISTINCT flow) AS flows FROM ivr_node GROUP BY kind ORDER BY kind"
    ),
)
report(
    "recording_consent_load",
    "telephony",
    "Recordings by consent",
    (
        "SELECT consent, COUNT(*) AS recordings, SUM(duration_seconds) AS duration_seconds, "
        "SUM(status = 'legal_hold') AS legal_hold, SUM(status = 'reviewed') AS reviewed, "
        "MIN(retention_until) AS earliest_retention FROM recording "
        "GROUP BY consent ORDER BY consent"
    ),
    alert=("legal_hold", 1),
)
report(
    "retention_category_load",
    "telephony",
    "Retention policies by category",
    (
        "SELECT category, COUNT(*) AS policies, SUM(status = 'active') AS active, "
        "MAX(retain_days) AS max_retain_days, MIN(retain_days) AS min_retain_days, "
        "COUNT(DISTINCT legal_basis) AS legal_bases FROM retention_policy "
        "GROUP BY category ORDER BY category"
    ),
)
report(
    "queue_telephony_depth",
    "telephony",
    "Telephony depth by queue",
    (
        "SELECT q.name AS queue, "
        "(SELECT COUNT(*) FROM extension e WHERE e.queue = q.id) AS extensions, "
        "(SELECT COUNT(*) FROM ivr_flow f WHERE f.queue = q.id) AS ivr_flows, "
        "(SELECT COUNT(*) FROM call c WHERE c.queue = q.id) AS calls FROM queue q "
        "WHERE EXISTS (SELECT 1 FROM extension e WHERE e.queue = q.id) "
        "OR EXISTS (SELECT 1 FROM ivr_flow f WHERE f.queue = q.id) ORDER BY q.name"
    ),
)
report(
    "site_trunk_depth",
    "telephony",
    "Trunk depth by site",
    (
        "SELECT s.name AS site, COUNT(*) AS trunks, SUM(t.channels) AS channels, "
        "SUM(t.monthly_cost) AS monthly_cost_cents, SUM(t.status = 'active') AS active "
        "FROM trunk t JOIN site s ON s.id = t.site GROUP BY s.name ORDER BY s.name"
    ),
)
