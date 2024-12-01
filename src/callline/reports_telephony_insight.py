"""Report declarations: telephony insight depth.

Second-order telephony views: provider/site trunk economics, number
prefix load, IVR version and digit shape, recording consent and
duration profiles, retention windows, and channel-cost bands. Money
stays in integer cents, ratios in basis points or x100 units, and
time-dependent views take ``as_of`` as a bound parameter.
"""

from callline.reports_engine import report

report(
    "trunk_provider_site_matrix",
    "telephony",
    "Trunk channels and cost by provider and site",
    (
        "SELECT t.provider AS provider, COALESCE(s.name, 'no-site') AS site, "
        "COUNT(*) AS trunks, SUM(t.channels) AS channels, "
        "SUM(t.monthly_cost) AS monthly_cost_cents, "
        "SUM(t.status = 'active') AS active_trunks, "
        "SUM(t.status = 'suspended') AS suspended_trunks, "
        "SUM(t.status = 'provisioning') AS provisioning_trunks, "
        "SUM(t.monthly_cost) / MAX(SUM(t.channels), 1) AS cost_per_channel_cents "
        "FROM trunk t LEFT JOIN site s ON s.id = t.site "
        "GROUP BY t.provider, s.name ORDER BY monthly_cost_cents DESC, t.provider, site"
    ),
    alert=("suspended_trunks", 0),
)

report(
    "extension_number_prefix_load",
    "telephony",
    "Extension load by number prefix",
    (
        "SELECT substr(number, 1, 2) AS prefix, COUNT(*) AS extensions, "
        "SUM(status = 'assigned') AS assigned, SUM(status = 'available') AS available, "
        "SUM(status = 'disabled') AS disabled, SUM(agent IS NOT NULL) AS agent_owned, "
        "SUM(queue IS NOT NULL) AS queue_owned, SUM(site IS NULL) AS without_site, "
        "SUM(status = 'assigned') * 10000 / COUNT(*) AS assigned_bp "
        "FROM extension GROUP BY prefix ORDER BY extensions DESC, prefix"
    ),
    alert=("disabled", 2),
)

report(
    "ivr_flow_version_span_by_queue",
    "telephony",
    "IVR flow versions and nodes by queue",
    (
        "WITH flows AS (SELECT queue, COUNT(*) AS flows, MIN(version) AS min_version, "
        "MAX(version) AS max_version, SUM(status = 'live') AS live_flows, "
        "SUM(status = 'draft') AS draft_flows, SUM(status = 'testing') AS testing_flows, "
        "SUM(status = 'retired') AS retired_flows FROM ivr_flow GROUP BY queue), "
        "nodes AS (SELECT f.queue AS queue, COUNT(n.id) AS nodes, "
        "COALESCE(SUM(n.status = 'active'), 0) AS active_nodes, "
        "COALESCE(SUM(n.status = 'retired'), 0) AS retired_nodes "
        "FROM ivr_flow f LEFT JOIN ivr_node n ON n.flow = f.id GROUP BY f.queue) "
        "SELECT q.name AS queue, flows.flows AS flows, flows.min_version AS min_version, "
        "flows.max_version AS max_version, flows.live_flows AS live_flows, "
        "flows.draft_flows AS draft_flows, flows.testing_flows AS testing_flows, "
        "flows.retired_flows AS retired_flows, nodes.nodes AS nodes, "
        "nodes.active_nodes AS active_nodes, nodes.retired_nodes AS retired_nodes "
        "FROM flows JOIN queue q ON q.id = flows.queue "
        "JOIN nodes ON nodes.queue = flows.queue ORDER BY q.name"
    ),
    alert=("draft_flows", 2),
)

report(
    "ivr_node_digit_coverage_by_flow",
    "telephony",
    "IVR node kinds and digit coverage by flow",
    (
        "SELECT f.name AS flow, f.status AS flow_status, COUNT(n.id) AS nodes, "
        "COALESCE(SUM(n.kind = 'menu'), 0) AS menu_nodes, "
        "COALESCE(SUM(n.kind = 'transfer'), 0) AS transfer_nodes, "
        "COALESCE(SUM(n.kind = 'voicemail'), 0) AS voicemail_nodes, "
        "COALESCE(SUM(n.digit IS NOT NULL AND n.digit != ''), 0) AS with_digit, "
        "COALESCE(SUM(n.status = 'active'), 0) AS active_nodes, "
        "COALESCE(SUM(n.digit IS NOT NULL AND n.digit != ''), 0) * 10000 "
        "/ MAX(COUNT(n.id), 1) AS digit_bp "
        "FROM ivr_flow f LEFT JOIN ivr_node n ON n.flow = f.id "
        "GROUP BY f.name, f.status ORDER BY f.name"
    ),
    alert=("menu_nodes", 5),
)

report(
    "recording_month_consent_profile",
    "telephony",
    "Recording volume, duration, and consent by month",
    (
        "SELECT substr(recorded_at, 1, 7) AS recorded_month, COUNT(*) AS recordings, "
        "SUM(duration_seconds) AS duration_seconds, "
        "SUM(duration_seconds) * 100 / COUNT(*) AS avg_duration_x100, "
        "SUM(consent) AS with_consent, SUM(consent = 0) AS without_consent, "
        "SUM(status = 'legal_hold') AS legal_hold, SUM(status = 'deleted') AS deleted, "
        "SUM(status != 'deleted' AND retention_until < :as_of) AS past_retention, "
        "SUM(consent) * 10000 / COUNT(*) AS consent_bp "
        "FROM recording GROUP BY recorded_month ORDER BY recorded_month"
    ),
    alert=("past_retention", 0),
)

report(
    "retention_policy_category_window",
    "telephony",
    "Retention policy windows by category",
    (
        "SELECT category, COUNT(*) AS policies, SUM(status = 'active') AS active_policies, "
        "SUM(status = 'draft') AS draft_policies, "
        "SUM(status = 'superseded') AS superseded_policies, "
        "MIN(retain_days) AS min_retain_days, MAX(retain_days) AS max_retain_days, "
        "SUM(retain_days) * 100 / COUNT(*) AS avg_retain_days_x100, "
        "COUNT(DISTINCT legal_basis) AS legal_bases "
        "FROM retention_policy GROUP BY category ORDER BY category"
    ),
    alert=("draft_policies", 1),
)

report(
    "trunk_channel_cost_bands",
    "telephony",
    "Trunk cost by channel-count band",
    (
        "SELECT CASE WHEN channels < 10 THEN 'under_10' "
        "WHEN channels < 30 THEN '10_29' WHEN channels < 100 THEN '30_99' "
        "ELSE '100_plus' END AS channel_band, COUNT(*) AS trunks, "
        "SUM(channels) AS channels, SUM(monthly_cost) AS monthly_cost_cents, "
        "SUM(status = 'active') AS active_trunks, "
        "SUM(monthly_cost) / MAX(SUM(channels), 1) AS cost_per_channel_cents, "
        "COUNT(DISTINCT provider) AS providers "
        "FROM trunk GROUP BY channel_band ORDER BY MIN(channels)"
    ),
    alert=("trunks", 5),
)

report(
    "recording_queue_duration_profile",
    "telephony",
    "Recording duration and retention by queue",
    (
        "SELECT q.name AS queue, COUNT(r.id) AS recordings, "
        "COALESCE(SUM(r.duration_seconds), 0) AS duration_seconds, "
        "COALESCE(SUM(r.duration_seconds) * 100 / MAX(COUNT(r.id), 1), 0) "
        "AS avg_duration_x100, COALESCE(SUM(r.consent), 0) AS with_consent, "
        "COALESCE(SUM(r.status = 'legal_hold'), 0) AS legal_hold, "
        "COALESCE(SUM(r.status = 'deleted'), 0) AS deleted, "
        "COALESCE(SUM(r.status != 'deleted' AND r.retention_until < :as_of), 0) "
        "AS past_retention FROM queue q JOIN call c ON c.queue = q.id "
        "JOIN recording r ON r.call = c.id GROUP BY q.name ORDER BY q.name"
    ),
    alert=("past_retention", 0),
)
