"""Report declarations: telephony."""

from callline.reports_engine import report

report(
    "trunks_by_provider",
    "telephony",
    "Trunk channels and cost by provider",
    (
        "SELECT provider, COUNT(*) AS trunks, SUM(channels) AS channels, "
        "SUM(monthly_cost) AS monthly_cost_cents FROM trunk WHERE status = 'active' "
        "GROUP BY provider ORDER BY channels DESC "
    ),
)

report(
    "extensions_by_status",
    "telephony",
    "Extensions by status",
    ("SELECT status, COUNT(*) AS extensions FROM extension GROUP BY status ORDER BY status "),
)

report(
    "ivr_flows_live",
    "telephony",
    "Live IVR flows",
    (
        "SELECT f.name, f.version, q.name AS queue, f.entry_number FROM ivr_flow f "
        "JOIN queue q ON q.id = f.queue WHERE f.status = 'live' ORDER BY f.name "
    ),
)

report(
    "ivr_nodes_by_kind",
    "telephony",
    "IVR nodes by kind",
    (
        "SELECT kind, COUNT(*) AS nodes FROM ivr_node WHERE status = 'active' GROUP "
        "BY kind ORDER BY nodes DESC "
    ),
)

report(
    "recordings_by_status",
    "telephony",
    "Recordings by status",
    (
        "SELECT status, COUNT(*) AS recordings, SUM(duration_seconds) AS seconds "
        "FROM recording GROUP BY status ORDER BY status "
    ),
)

report(
    "recordings_past_retention",
    "telephony",
    "Recordings past retention",
    (
        "SELECT r.code, r.retention_until, r.duration_seconds FROM recording r "
        "WHERE r.status IN ('stored','reviewed') AND r.retention_until < :as_of "
        "ORDER BY r.retention_until "
    ),
    alert=("duration_seconds", 0),
)

report(
    "retention_policies",
    "telephony",
    "Retention policies by category",
    (
        "SELECT category, COUNT(*) AS policies, MAX(retain_days) AS max_days FROM "
        "retention_policy WHERE status = 'active' GROUP BY category ORDER BY "
        "category "
    ),
)

report(
    "trunk_utilisation_headroom",
    "telephony",
    "Trunk channel headroom",
    (
        "SELECT t.name AS trunk, t.channels, COUNT(e.id) AS assigned_extensions, "
        "t.channels - COUNT(e.id) AS headroom_channels FROM trunk t LEFT JOIN "
        "extension e ON e.site = t.site AND e.status = 'assigned' GROUP BY "
        "t.name, t.channels ORDER BY headroom_channels DESC "
    ),
)

report(
    "extensions_by_site",
    "telephony",
    "Extensions by site and status",
    (
        "SELECT s.name AS site, e.status, COUNT(*) AS extensions FROM extension e "
        "LEFT JOIN site s ON s.id = e.site GROUP BY s.name, e.status ORDER BY "
        "extensions DESC "
    ),
)

report(
    "recordings_by_queue",
    "telephony",
    "Recordings by queue",
    (
        "SELECT q.name AS queue, COUNT(*) AS recordings FROM recording r JOIN call "
        "c ON c.id = r.call JOIN queue q ON q.id = c.queue GROUP BY q.name ORDER BY "
        "recordings DESC "
    ),
)
