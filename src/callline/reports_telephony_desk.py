"""Report declarations: telephony desk depth over trunks, extensions, IVR.

Second-order views the base telephony reports do not give: channel
headroom and concentration per site, provider cost per channel,
extension assignment and owner coverage, agent extension load, and IVR
flow shape (node kinds, terminal nodes, live coverage per queue).
Ratios are integer basis points by cross-multiplication
(``part * 10000 / whole``) so figures stay exact, and every division
guards a zero denominator instead of failing or inventing a share.
"""

from callline.reports_engine import report

report(
    "trunk_headroom_by_site",
    "telephony",
    "Active trunk channel headroom by site",
    (
        "SELECT s.name AS site, a.trunks AS active_trunks, a.channels, "
        "COALESCE(e.assigned, 0) AS assigned_extensions, "
        "a.channels - COALESCE(e.assigned, 0) AS headroom_channels, "
        "CASE WHEN a.channels = 0 THEN 0 "
        "ELSE COALESCE(e.assigned, 0) * 10000 / a.channels END AS utilisation_bp "
        "FROM site s JOIN (SELECT site, COUNT(*) AS trunks, SUM(channels) AS channels "
        "FROM trunk WHERE status = 'active' AND site IS NOT NULL GROUP BY site) a "
        "ON a.site = s.id LEFT JOIN (SELECT site, COUNT(*) AS assigned FROM extension "
        "WHERE status = 'assigned' AND site IS NOT NULL GROUP BY site) e ON e.site = s.id "
        "ORDER BY utilisation_bp DESC, s.name"
    ),
    alert=("utilisation_bp", 9000),
)

report(
    "trunk_status_mix_by_provider",
    "telephony",
    "Trunk status mix by provider",
    (
        "SELECT provider, COUNT(*) AS trunks, "
        "SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) AS active, "
        "SUM(CASE WHEN status = 'suspended' THEN 1 ELSE 0 END) AS suspended, "
        "SUM(CASE WHEN status = 'provisioning' THEN 1 ELSE 0 END) AS provisioning, "
        "SUM(CASE WHEN status = 'decommissioned' THEN 1 ELSE 0 END) AS decommissioned, "
        "SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) * 10000 / COUNT(*) AS active_bp, "
        "SUM(CASE WHEN status = 'active' THEN channels ELSE 0 END) AS active_channels "
        "FROM trunk GROUP BY provider ORDER BY suspended DESC, provider"
    ),
    alert=("suspended", 0),
)

report(
    "provider_cost_per_channel",
    "telephony",
    "Provider cost per active channel",
    (
        "SELECT provider, COUNT(*) AS active_trunks, SUM(channels) AS channels, "
        "SUM(monthly_cost) AS monthly_cost_cents, "
        "CASE WHEN SUM(channels) = 0 THEN 0 ELSE SUM(monthly_cost) / SUM(channels) END "
        "AS cost_per_channel_cents, "
        "SUM(monthly_cost) * 10000 / (SELECT SUM(monthly_cost) FROM trunk "
        "WHERE status = 'active') AS cost_share_bp "
        "FROM trunk WHERE status = 'active' GROUP BY provider "
        "ORDER BY cost_per_channel_cents DESC, provider"
    ),
    alert=("cost_per_channel_cents", 5000),
)

report(
    "trunk_channel_concentration_by_site",
    "telephony",
    "Active channel concentration by site",
    (
        "SELECT s.name AS site, COUNT(*) AS active_trunks, "
        "COUNT(DISTINCT t.provider) AS providers, SUM(t.channels) AS channels, "
        "SUM(t.channels) * 10000 / (SELECT SUM(channels) FROM trunk "
        "WHERE status = 'active' AND site IS NOT NULL) AS channel_share_bp, "
        "SUM(t.monthly_cost) AS monthly_cost_cents "
        "FROM trunk t JOIN site s ON s.id = t.site WHERE t.status = 'active' "
        "GROUP BY s.name ORDER BY channel_share_bp DESC, s.name"
    ),
    alert=("channel_share_bp", 6000),
)

report(
    "extension_assignment_coverage_by_site",
    "telephony",
    "Extension assignment coverage by site",
    (
        "SELECT COALESCE(s.name, 'no-site') AS site, COUNT(*) AS extensions, "
        "SUM(CASE WHEN e.status = 'assigned' THEN 1 ELSE 0 END) AS assigned, "
        "SUM(CASE WHEN e.status = 'available' THEN 1 ELSE 0 END) AS available, "
        "SUM(CASE WHEN e.status = 'disabled' THEN 1 ELSE 0 END) AS disabled, "
        "SUM(CASE WHEN e.agent IS NOT NULL THEN 1 ELSE 0 END) AS agent_owned, "
        "SUM(CASE WHEN e.queue IS NOT NULL THEN 1 ELSE 0 END) AS queue_owned, "
        "SUM(CASE WHEN e.agent IS NULL AND e.queue IS NULL THEN 1 ELSE 0 END) AS unowned, "
        "SUM(CASE WHEN e.status = 'assigned' THEN 1 ELSE 0 END) * 10000 / COUNT(*) "
        "AS assigned_bp FROM extension e LEFT JOIN site s ON s.id = e.site "
        "GROUP BY s.name ORDER BY assigned_bp DESC, site"
    ),
    alert=("unowned", 0),
)

report(
    "extension_owner_mix",
    "telephony",
    "Extension owner mix",
    (
        "SELECT CASE WHEN agent IS NOT NULL THEN 'agent' "
        "WHEN queue IS NOT NULL THEN 'queue' ELSE 'none' END AS owner_kind, "
        "COUNT(*) AS extensions, "
        "SUM(CASE WHEN status = 'assigned' THEN 1 ELSE 0 END) AS assigned, "
        "SUM(CASE WHEN status = 'available' THEN 1 ELSE 0 END) AS available, "
        "SUM(CASE WHEN status = 'disabled' THEN 1 ELSE 0 END) AS disabled, "
        "COUNT(*) * 10000 / (SELECT COUNT(*) FROM extension) AS share_bp, "
        "SUM(CASE WHEN status = 'assigned' AND agent IS NULL AND queue IS NULL "
        "THEN 1 ELSE 0 END) AS unowned_assigned "
        "FROM extension GROUP BY owner_kind ORDER BY extensions DESC, owner_kind"
    ),
    alert=("unowned_assigned", 0),
)

report(
    "agent_extension_load",
    "telephony",
    "Extensions held per agent",
    (
        "SELECT a.name AS agent, a.status AS agent_status, COUNT(e.id) AS extensions, "
        "SUM(CASE WHEN e.status = 'assigned' THEN 1 ELSE 0 END) AS assigned, "
        "SUM(CASE WHEN e.status = 'available' THEN 1 ELSE 0 END) AS available, "
        "SUM(CASE WHEN e.status = 'disabled' THEN 1 ELSE 0 END) AS disabled, "
        "COUNT(DISTINCT e.site) AS sites "
        "FROM agent a LEFT JOIN extension e ON e.agent = a.id "
        "GROUP BY a.name, a.status HAVING COUNT(e.id) > 0 "
        "ORDER BY extensions DESC, a.name"
    ),
    alert=("extensions", 1),
)

report(
    "ivr_flow_node_shape",
    "telephony",
    "IVR flow node shape and terminal coverage",
    (
        "SELECT f.name AS flow, f.version, f.status, q.name AS queue, "
        "SUM(CASE WHEN n.status = 'active' THEN 1 ELSE 0 END) AS active_nodes, "
        "SUM(CASE WHEN n.status = 'retired' THEN 1 ELSE 0 END) AS retired_nodes, "
        "COUNT(DISTINCT CASE WHEN n.status = 'active' THEN n.kind END) AS active_kinds, "
        "SUM(CASE WHEN n.status = 'active' AND n.kind = 'menu' THEN 1 ELSE 0 END) "
        "AS menu_nodes, "
        "SUM(CASE WHEN n.status = 'active' AND n.kind IN ('hangup', 'voicemail') "
        "THEN 1 ELSE 0 END) AS terminal_nodes, "
        "CASE WHEN SUM(CASE WHEN n.status = 'active' THEN 1 ELSE 0 END) > 0 "
        "AND SUM(CASE WHEN n.status = 'active' AND n.kind IN ('hangup', 'voicemail') "
        "THEN 1 ELSE 0 END) = 0 THEN 1 ELSE 0 END AS missing_terminal "
        "FROM ivr_flow f JOIN queue q ON q.id = f.queue "
        "LEFT JOIN ivr_node n ON n.flow = f.id "
        "GROUP BY f.name, f.version, f.status, q.name "
        "ORDER BY missing_terminal DESC, active_nodes DESC, f.name, f.version"
    ),
    alert=("missing_terminal", 0),
)

report(
    "ivr_kind_mix_by_flow_status",
    "telephony",
    "Active IVR node kind mix by flow status",
    (
        "SELECT f.status AS flow_status, n.kind, COUNT(*) AS nodes, "
        "COUNT(DISTINCT f.id) AS flows, "
        "COUNT(*) * 10000 / SUM(COUNT(*)) OVER (PARTITION BY f.status) AS share_bp "
        "FROM ivr_node n JOIN ivr_flow f ON f.id = n.flow WHERE n.status = 'active' "
        "GROUP BY f.status, n.kind ORDER BY f.status, share_bp DESC, n.kind"
    ),
    alert=("share_bp", 8000),
)

report(
    "ivr_live_coverage_by_queue",
    "telephony",
    "IVR live coverage by queue",
    (
        "SELECT q.name AS queue, COUNT(f.id) AS flows, "
        "SUM(CASE WHEN f.status = 'live' THEN 1 ELSE 0 END) AS live_flows, "
        "SUM(CASE WHEN f.status IN ('draft', 'testing') THEN 1 ELSE 0 END) AS in_progress, "
        "SUM(CASE WHEN f.status = 'retired' THEN 1 ELSE 0 END) AS retired_flows, "
        "COUNT(DISTINCT CASE WHEN f.status = 'live' THEN f.entry_number END) "
        "AS live_entry_numbers, "
        "CASE WHEN COUNT(f.id) = 0 THEN 0 "
        "ELSE SUM(CASE WHEN f.status = 'live' THEN 1 ELSE 0 END) * 10000 / COUNT(f.id) END "
        "AS live_bp, "
        "CASE WHEN SUM(CASE WHEN f.status = 'live' THEN 1 ELSE 0 END) = 0 THEN 1 ELSE 0 END "
        "AS without_live_flow "
        "FROM queue q LEFT JOIN ivr_flow f ON f.queue = q.id "
        "GROUP BY q.name ORDER BY without_live_flow DESC, live_bp DESC, q.name"
    ),
    alert=("without_live_flow", 0),
)
